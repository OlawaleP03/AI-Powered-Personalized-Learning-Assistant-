"""Research calculations used by the dashboard.

The important research model is implemented in run_ancova(). All functions
return plain Python dictionaries or pandas DataFrames so the analysis remains
separate from the Streamlit user interface.
"""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import f as f_distribution
from scipy.stats import t as t_distribution

from content import QUESTIONNAIRE, THEME_PATTERNS


def records_to_dataframe(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Flatten stored JSON records into one analysis-ready table."""
    rows = []
    for record in records:
        condition = record.get("condition")
        if condition == "Comparison":
            condition = "Conventional Study"
        maximum = float(record.get("test_maximum", 5) or 5)
        pre_score = record.get("pre_score")
        post_score = record.get("post_score")
        pre_percent = (float(pre_score) / maximum * 100) if pre_score is not None else np.nan
        post_percent = (float(post_score) / maximum * 100) if post_score is not None else np.nan
        row = {
            "participant_code": record.get("participant_code"),
            "condition": condition,
            "learning_source": record.get("learning_source", "Built-in topic"),
            "learning_source_type": record.get("learning_source_type", "sample"),
            "pre_score": pre_score,
            "post_score": post_score,
            "test_maximum": maximum,
            "question_count": int(record.get("question_count", maximum)),
            "academic_level": record.get("academic_level", "Not recorded"),
            "consent_confirmed": bool(record.get("consent_confirmed", False)),
            "consent_recorded_at": record.get("consent_recorded_at"),
            "gain": (post_score - pre_score) if pre_score is not None and post_score is not None else np.nan,
            "pre_percent": pre_percent,
            "post_percent": post_percent,
            "gain_percent": post_percent - pre_percent,
            "verified": bool(record.get("verified")),
            "reflection": record.get("reflection", ""),
            "synthetic": bool(record.get("synthetic", False)),
            "completed_at": record.get("completed_at"),
        }
        for key in QUESTIONNAIRE:
            row[key] = record.get("questionnaire", {}).get(key)
        rows.append(row)
    return pd.DataFrame(rows)


def descriptive_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate group sample size and pre-test, post-test, and gain summaries."""
    if frame.empty:
        return pd.DataFrame()
    complete = frame.dropna(subset=["condition", "pre_score", "post_score"])
    if complete.empty:
        return pd.DataFrame()
    return (
        complete.groupby("condition", as_index=False)
        .agg(
            n=("participant_code", "count"),
            pre_mean=("pre_percent", "mean"),
            pre_sd=("pre_percent", "std"),
            post_mean=("post_percent", "mean"),
            post_sd=("post_percent", "std"),
            gain_mean=("gain_percent", "mean"),
            gain_median=("gain_percent", "median"),
        )
        .round(3)
    )


def run_ancova(frame: pd.DataFrame) -> dict[str, Any]:
    """Fit post-test percentage = study condition + pre-test percentage.

    The condition coefficient estimates the adjusted post-test difference
    between Guided AI and Conventional Study while statistically controlling for the
    participant's baseline pre-test score.
    """
    required = {"condition", "pre_percent", "post_percent"}
    if frame.empty or not required.issubset(frame.columns):
        return {"ready": False, "reason": "No complete study records are available."}

    data = frame.dropna(subset=list(required)).copy()
    data = data[data["condition"].isin(["Conventional Study", "Guided AI"])]
    if len(data) < 8:
        return {"ready": False, "reason": "At least eight complete records are required for the demonstration model."}
    if data["condition"].nunique() < 2:
        return {"ready": False, "reason": "Both Guided AI and Conventional Study records are required."}
    if data["pre_percent"].nunique() < 2:
        return {"ready": False, "reason": "Pre-test scores need variation for ANCOVA."}

    # Design matrix columns: intercept, group indicator, baseline pre-test.
    group_indicator = (data["condition"] == "Guided AI").astype(float).to_numpy()
    baseline = data["pre_percent"].astype(float).to_numpy()
    outcome = data["post_percent"].astype(float).to_numpy()
    design = np.column_stack([np.ones(len(data)), group_indicator, baseline])

    # Ordinary least squares: beta = (X'X)^(-1)X'y.
    xtx = design.T @ design
    if np.linalg.matrix_rank(xtx) < xtx.shape[0]:
        return {"ready": False, "reason": "The current records do not provide an estimable ANCOVA model."}
    xtx_inverse = np.linalg.inv(xtx)
    coefficients = xtx_inverse @ design.T @ outcome
    fitted = design @ coefficients
    residuals = outcome - fitted
    residual_ss = float(residuals @ residuals)
    degrees_error = len(data) - design.shape[1]
    if degrees_error <= 0:
        return {"ready": False, "reason": "The model has no residual degrees of freedom."}

    residual_variance = residual_ss / degrees_error
    covariance = residual_variance * xtx_inverse
    group_standard_error = float(np.sqrt(max(covariance[1, 1], 0)))
    if not np.isfinite(group_standard_error) or group_standard_error == 0:
        return {"ready": False, "reason": "The adjusted group uncertainty could not be estimated."}

    adjusted_difference = float(coefficients[1])
    t_statistic = adjusted_difference / group_standard_error
    f_statistic = float(t_statistic**2)
    p_value = float(f_distribution.sf(f_statistic, 1, degrees_error))
    critical_value = float(t_distribution.ppf(0.975, degrees_error))
    confidence_interval = [
        adjusted_difference - critical_value * group_standard_error,
        adjusted_difference + critical_value * group_standard_error,
    ]
    partial_eta_squared = f_statistic / (f_statistic + degrees_error)

    baseline_mean = float(baseline.mean())
    adjusted_conventional_mean = float(coefficients[0] + coefficients[2] * baseline_mean)
    adjusted_ai_mean = float(adjusted_conventional_mean + coefficients[1])
    total_ss = float(((outcome - outcome.mean()) ** 2).sum())
    r_squared = 1 - residual_ss / total_ss if total_ss else np.nan

    return {
        "ready": True,
        "n": int(len(data)),
        "formula": "post_percent ~ C(condition) + pre_percent",
        "adjusted_difference": adjusted_difference,
        "confidence_interval": confidence_interval,
        "f_statistic": f_statistic,
        "p_value": p_value,
        "partial_eta_squared": float(partial_eta_squared),
        "adjusted_conventional_mean": adjusted_conventional_mean,
        "adjusted_ai_mean": adjusted_ai_mean,
        "r_squared": float(r_squared),
    }


def questionnaire_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Return the sample size, mean, and median for each questionnaire item."""
    rows = []
    for key, label in QUESTIONNAIRE.items():
        if key not in frame.columns:
            continue
        values = pd.to_numeric(frame[key], errors="coerce").dropna()
        rows.append(
            {
                "construct": key.replace("_", " ").title(),
                "question": label,
                "n": int(values.count()),
                "mean": round(float(values.mean()), 3) if not values.empty else np.nan,
                "median": round(float(values.median()), 3) if not values.empty else np.nan,
            }
        )
    return pd.DataFrame(rows)


def code_themes(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Apply transparent keyword-assisted provisional codes to reflections."""
    rows = []
    reflections = [str(record.get("reflection", "")) for record in records]
    for theme, patterns in THEME_PATTERNS.items():
        matches = []
        for reflection in reflections:
            lowered = reflection.lower()
            if reflection and any(pattern in lowered for pattern in patterns):
                matches.append(reflection)
        rows.append(
            {
                "theme": theme,
                "coded_segments": len(matches),
                "example": matches[0] if matches else "",
            }
        )
    return pd.DataFrame(rows).sort_values("coded_segments", ascending=False)


def records_to_csv(frame: pd.DataFrame) -> bytes:
    """Create the downloadable CSV used by the dashboard button."""
    return frame.to_csv(index=False).encode("utf-8")


def generate_demo_records(count: int = 40, seed: int = 93) -> list[dict[str, Any]]:
    """Generate clearly labelled fictional data for presentation testing."""
    rng = np.random.default_rng(seed)
    reflections = [
        "The hint was clear and helped me understand the example; I checked the reference.",
        "One explanation was unclear, so I verified it with the course notes.",
        "I would not want to depend on the assistant without thinking for myself.",
        "Privacy matters, so I avoided entering personal data.",
    ]
    output = []
    for index in range(count):
        condition = "Conventional Study" if index < count / 2 else "Guided AI"
        pre_score = int(np.clip(np.rint(rng.normal(2.7, 1.1)), 0, 5))
        treatment = 0.65 if condition == "Guided AI" else 0.2
        post_score = int(np.clip(np.rint(pre_score + rng.normal(0.8 + treatment, 0.75)), 0, 5))
        questionnaire = {
            key: int(np.clip(np.rint(rng.normal(4.1 if condition == "Guided AI" else 3.5, 0.7)), 1, 5))
            for key in QUESTIONNAIRE
        }
        output.append(
            {
                "participant_code": f"SYN-{index + 1:02d}",
                "condition": condition,
                "learning_source": "Synthetic sample topic",
                "learning_source_type": "sample",
                "pre_score": pre_score,
                "post_score": post_score,
                "test_maximum": 5,
                "question_count": 5,
                "academic_level": "Undergraduate" if index % 3 else "Graduate",
                "consent_confirmed": True,
                "consent_recorded_at": "2026-11-12T11:55:00+01:00",
                "questionnaire": questionnaire,
                "verified": bool(index % 4 != 0),
                "reflection": reflections[index % len(reflections)],
                "interactions": [],
                "synthetic": True,
                "completed_at": "2026-11-12T12:00:00+01:00",
            }
        )
    return output


def pretty_json(value: Any) -> str:
    """Small debugging helper for inspecting a record during development."""
    return json.dumps(value, indent=2, default=str)
