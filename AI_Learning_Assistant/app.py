"""Streamlit user interface for the simplified research prototype.

RUN:
    streamlit run app.py

The application contains only two main pages:
1. Study Session
2. Research Dashboard

Every button is immediately followed by the named handler it calls. See
CODE_GUIDE.md for a complete button-to-function map.
"""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

import pandas as pd
import streamlit as st

from analysis import (
    code_themes,
    descriptive_summary,
    generate_demo_records,
    questionnaire_summary,
    records_to_csv,
    records_to_dataframe,
    run_ancova,
)
from content import QUESTIONNAIRE, TOPICS, build_sample_assessments
from file_processing import build_uploaded_assessments, build_uploaded_material, extract_uploaded_text
from storage import append_record, clear_records, load_records, save_records


st.set_page_config(
    page_title="Personalized Learning Research Prototype",
    page_icon="🎓",
    layout="wide",
)


st.markdown(
    """
    <style>
    .block-container {max-width: 1180px; padding-top: 2rem;}
    .app-header {padding: 1rem 1.35rem; margin-bottom: 1rem; border-radius: 16px;
        background: linear-gradient(110deg, #0b1f33 0%, #0d5f63 72%, #0f766e 100%);
        border: 1px solid #2dd4bf; box-shadow: 0 8px 24px rgba(0, 0, 0, .22);}
    .app-header h1 {margin: 0; color: #f8fafc; font-size: clamp(1.75rem, 4vw, 2.65rem);
        letter-spacing: -.025em;}
    .app-header p {margin: .25rem 0 0; color: #d8fffb;}
    .hero {padding: 1.5rem 1.7rem; border-radius: 18px; color: white;
           background: linear-gradient(120deg, #102a43, #146c94); margin-bottom: 1.2rem;}
    .hero h1 {margin: 0 0 .35rem 0; font-size: 2.1rem;}
    .hero p {margin: 0; opacity: .9;}
    .stage {padding: .65rem 1rem; border-left: 5px solid #159895;
            background: #eef9f8; color: #102a43; border-radius: 8px; margin-bottom: 1rem;}
    .stage * {color: #102a43 !important;}
    .small-note {color: #52606d; font-size: .9rem;}
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #17324d 0%, #0d5f63 100%);
        border: 1px solid #2dd4bf;
        border-left: 5px solid #2dd4bf;
        padding: .9rem 1rem;
        border-radius: 14px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, .22);
    }
    div[data-testid="stMetric"] * {
        color: #f8fafc !important;
    }
    div[data-testid="stMetricLabel"] {
        opacity: .88;
        font-weight: 650;
    }
    div[data-testid="stMetricValue"] {
        font-weight: 750;
        letter-spacing: -.02em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="app-header"><h1>AI-Personalized Learning Assistant</h1>'
    '<p>Choose a sample topic or learn from your own uploaded material.</p></div>',
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------------------------


def initialize_session_state() -> None:
    """Create the variables used across Streamlit reruns."""
    defaults = {
        "stage": "start",
        "participant_code": "",
        "condition": "",
        "pre_score": None,
        "post_score": None,
        "pre_answers": {},
        "test_maximum": 5,
        "question_count": 5,
        "academic_level": "Undergraduate",
        "consent_confirmed": False,
        "consent_recorded_at": "",
        "selected_topic": "Binary numbers",
        "learning_source_type": "sample",
        "learning_source_label": "Binary numbers",
        "custom_material_name": "",
        "custom_material_text": "",
        "interactions": [],
        "session_saved": False,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def reset_session_values() -> None:
    """Restore only the study-session variables to their initial state."""
    for key in [
        "stage", "participant_code", "condition", "pre_score", "post_score", "pre_answers",
        "test_maximum", "question_count", "academic_level", "consent_confirmed", "consent_recorded_at",
        "selected_topic", "learning_source_type", "learning_source_label",
        "custom_material_name", "custom_material_text", "interactions", "session_saved",
    ]:
        st.session_state.pop(key, None)
    for key in list(st.session_state):
        if key.startswith(("pretest_form_", "posttest_form_", "questionnaire_")) or key in {
            "consent_voluntary_checkbox",
            "consent_data_checkbox",
        }:
            st.session_state.pop(key, None)
    initialize_session_state()


# ---------------------------------------------------------------------------
# BUTTON HANDLERS: STUDY SESSION
# ---------------------------------------------------------------------------


def handle_select_sample_topic(topic_name: str) -> None:
    """Use one of the built-in computer-science topics for the next session."""
    st.session_state.selected_topic = topic_name
    st.session_state.learning_source_type = "sample"
    st.session_state.learning_source_label = topic_name
    st.session_state.custom_material_name = ""
    st.session_state.custom_material_text = ""
    st.success(f"Learning topic selected: {topic_name}")


def handle_set_question_count(question_count: int) -> None:
    """Set the number of questions used in both pre-test and post-test."""
    if st.session_state.learning_source_type == "uploaded" and st.session_state.custom_material_text:
        try:
            build_uploaded_assessments(
                st.session_state.custom_material_name,
                st.session_state.custom_material_text,
                int(question_count),
            )
        except ValueError as error:
            st.error(str(error))
            return
    st.session_state.question_count = int(question_count)
    st.session_state.test_maximum = int(question_count)
    st.success(f"Each assessment will contain {question_count} questions.")


def handle_save_consent(voluntary: bool, data_consent: bool) -> None:
    """Record informed consent only when both required statements are accepted."""
    if not voluntary or not data_consent:
        st.error("Confirm both consent statements before beginning the study.")
        return
    st.session_state.consent_confirmed = True
    st.session_state.consent_recorded_at = datetime.now().astimezone().isoformat()
    st.success("Consent recorded. You may continue to the Study Workflow tab.")


def handle_use_uploaded_file(uploaded_file) -> None:
    """Extract an uploaded file and use it as the next learning source."""
    if uploaded_file is None:
        st.error("Choose a file before selecting it as the learning source.")
        return
    try:
        extracted_text = extract_uploaded_text(uploaded_file)
        build_uploaded_assessments(uploaded_file.name, extracted_text, st.session_state.question_count)
    except (ValueError, OSError, ImportError) as error:
        st.error(str(error))
        return
    st.session_state.learning_source_type = "uploaded"
    st.session_state.learning_source_label = uploaded_file.name
    st.session_state.custom_material_name = uploaded_file.name
    st.session_state.custom_material_text = extracted_text
    st.success(f"Uploaded material ready: {uploaded_file.name}")


def current_learning_material() -> tuple[str, dict]:
    """Return the selected sample topic or a topic built from the uploaded file."""
    if st.session_state.learning_source_type == "uploaded" and st.session_state.custom_material_text:
        label = st.session_state.custom_material_name
        return label, build_uploaded_material(label, st.session_state.custom_material_text)
    label = st.session_state.selected_topic
    return label, TOPICS[label]


def current_assessments() -> tuple[list[dict], list[dict]]:
    """Return pre/post questions built only from the selected learning source."""
    if st.session_state.learning_source_type == "uploaded" and st.session_state.custom_material_text:
        return build_uploaded_assessments(
            st.session_state.custom_material_name,
            st.session_state.custom_material_text,
            st.session_state.question_count,
        )
    return build_sample_assessments(st.session_state.selected_topic, st.session_state.question_count)


def handle_start_session(participant_code: str, allocation: str) -> None:
    """Validate the anonymous code, allocate a condition, and open the pre-test."""
    if not st.session_state.consent_confirmed:
        st.error("Open the Consent tab and confirm both statements before starting the study.")
        return
    code = participant_code.strip()
    if not code:
        st.error("Enter an anonymous participant code before starting.")
        return
    if allocation == "Random assignment":
        condition = "Guided AI" if uuid4().int % 2 else "Conventional Study"
    else:
        condition = allocation
    st.session_state.participant_code = code
    st.session_state.condition = condition
    st.session_state.stage = "pretest"
    st.session_state.interactions = [
        {"event": "session_started", "condition": condition, "time": datetime.now().isoformat()}
    ]
    st.rerun()


def score_test(items: list[dict], answers: dict[int, str]) -> int:
    """Award one point for every selected answer matching the answer key."""
    return sum(answers.get(index) == item["answer"] for index, item in enumerate(items))


def handle_submit_pretest(items: list[dict], answers: dict[int, str]) -> None:
    """Calculate the baseline score and open the question review."""
    st.session_state.pre_score = score_test(items, answers)
    st.session_state.pre_answers = answers
    st.session_state.test_maximum = len(items)
    st.session_state.stage = "pretest_review"
    st.session_state.interactions.append(
        {"event": "pretest_submitted", "score": st.session_state.pre_score, "time": datetime.now().isoformat()}
    )
    st.rerun()


def handle_continue_from_review() -> None:
    """Move from the reviewed pre-test into the learning activity."""
    st.session_state.interactions.append(
        {"event": "pretest_review_completed", "time": datetime.now().isoformat()}
    )
    st.session_state.stage = "learning"
    st.rerun()


def handle_finish_learning() -> None:
    """End the learning activity and open the post-test."""
    st.session_state.interactions.append(
        {"event": "learning_completed", "time": datetime.now().isoformat()}
    )
    st.session_state.stage = "posttest"
    st.rerun()


def handle_submit_posttest(items: list[dict], answers: dict[int, str]) -> None:
    """Calculate the outcome score and open the final questionnaire."""
    st.session_state.post_score = score_test(items, answers)
    st.session_state.stage = "questionnaire"
    st.session_state.interactions.append(
        {"event": "posttest_submitted", "score": st.session_state.post_score, "time": datetime.now().isoformat()}
    )
    st.rerun()


def handle_save_study(questionnaire: dict[str, int], verified: bool, reflection: str) -> None:
    """Build and persist the final anonymous research record."""
    record = {
        "participant_code": st.session_state.participant_code,
        "condition": st.session_state.condition,
        "learning_source": st.session_state.learning_source_label,
        "learning_source_type": st.session_state.learning_source_type,
        "pre_score": st.session_state.pre_score,
        "post_score": st.session_state.post_score,
        "pre_answers": st.session_state.pre_answers,
        "test_maximum": st.session_state.test_maximum,
        "question_count": st.session_state.question_count,
        "academic_level": st.session_state.academic_level,
        "consent_confirmed": st.session_state.consent_confirmed,
        "consent_recorded_at": st.session_state.consent_recorded_at,
        "questionnaire": questionnaire,
        "verified": verified,
        "reflection": reflection.strip(),
        "interactions": st.session_state.interactions,
        "synthetic": False,
        "completed_at": datetime.now().astimezone().isoformat(),
    }
    append_record(record)
    st.session_state.session_saved = True
    st.session_state.stage = "complete"
    st.rerun()


def handle_reset_session() -> None:
    """Start a new blank study session without deleting research records."""
    reset_session_values()
    st.rerun()


def handle_back() -> None:
    """Move to the preceding study stage without saving a duplicate record."""
    previous_stage = {
        "pretest": "start",
        "pretest_review": "pretest",
        "learning": "pretest_review",
        "posttest": "learning",
        "questionnaire": "posttest",
    }.get(st.session_state.stage)
    if previous_stage is None:
        return
    st.session_state.interactions.append(
        {
            "event": "back_selected",
            "from_stage": st.session_state.stage,
            "to_stage": previous_stage,
            "time": datetime.now().isoformat(),
        }
    )
    st.session_state.stage = previous_stage
    st.rerun()


# ---------------------------------------------------------------------------
# BUTTON HANDLERS: RESEARCH DASHBOARD
# ---------------------------------------------------------------------------


def handle_load_demo_data() -> None:
    """Replace prior synthetic records with a reproducible 40-record demo."""
    observed = [record for record in load_records() if not record.get("synthetic")]
    save_records(observed + generate_demo_records())
    st.success("Synthetic demonstration records loaded.")


def handle_clear_records() -> None:
    """Delete all locally stored observed and synthetic research records."""
    clear_records()
    st.success("All local research records were cleared.")


# ---------------------------------------------------------------------------
# USER INTERFACE COMPONENTS
# ---------------------------------------------------------------------------


def render_test(items: list[dict], form_key: str, button_label: str) -> dict[int, str] | None:
    """Render a reusable mixed-format assessment without pre-test hints."""
    with st.form(form_key):
        answers = {}
        for index, item in enumerate(items):
            question_type = item.get("question_type", "Multiple choice")
            answers[index] = st.radio(
                f"{index + 1}. [{question_type}] {item['question']}",
                item["options"],
                index=None,
                key=f"{form_key}_{index}",
            )
        submitted = st.form_submit_button(button_label, type="primary")
    if not submitted:
        return None
    if any(answer is None for answer in answers.values()):
        st.warning("Answer every question before submitting.")
        return None
    return answers


def render_pretest_review(items: list[dict], answers: dict[int, str]) -> None:
    """Show the total score and correct/incorrect status without corrections."""
    st.subheader("Pre-test completed")
    st.metric("Your pre-test score", f"{st.session_state.pre_score}/{st.session_state.test_maximum}")
    st.write("Your responses are listed below. Corrections are not shown at this stage.")
    for index, item in enumerate(items):
        learner_answer = answers.get(index, "No answer")
        correct = learner_answer == item["answer"]
        with st.container(border=True):
            st.markdown(f"**Question {index + 1} — {item.get('question_type', 'Question')}**")
            st.write(item["question"])
            st.write(f"**Your answer:** {learner_answer}")
            if correct:
                st.success("Correct")
            else:
                st.error("Incorrect")
    if st.session_state.condition == "Conventional Study":
        st.info(
            "Before continuing, refer to your conventional study materials—such as course notes, "
            "textbooks, or instructor-provided resources—to improve your understanding of the selected topic."
        )
    else:
        st.info(
            "Corrections are not shown at this stage. The Guided AI learning activity will review every "
            "pre-test question with you."
        )


def render_guided_question_review(items: list[dict], answers: dict[int, str]) -> None:
    """Use the Guided AI learning stage to review every pre-test question."""
    st.subheader("Guided review of your pre-test")
    st.write("Open each question to compare your response with the source-based explanation.")
    for index, item in enumerate(items):
        learner_answer = answers.get(index, "No answer")
        correct = learner_answer == item["answer"]
        status = "Correct" if correct else "Needs review"
        with st.expander(f"Question {index + 1}: {status}"):
            st.write(item["question"])
            st.write(f"**Your answer:** {learner_answer}")
            st.write(f"**Correct answer:** {item['answer']}")
            st.write(f"**Explanation:** {item.get('explanation', item['answer'])}")
            st.write(
                f"**Study guidance:** {item.get('study_guidance', item.get('hint', 'Review the relevant rule in the source.'))}"
            )
            st.caption(f"Reference: {item.get('reference', st.session_state.learning_source_label)}")


def render_learning_source_tab() -> None:
    """Render the sample-topic dropdown and custom-file uploader."""
    st.subheader("Choose what you want to learn")
    if st.session_state.stage != "start":
        st.info(
            f"The current session is using **{st.session_state.learning_source_label}**. "
            "Start another session before changing the source."
        )
        return

    options = list(TOPICS)
    selection = st.selectbox(
        "Choose a sample computer-science topic",
        options,
        index=options.index(st.session_state.selected_topic),
        key="learning_source_dropdown",
        help="Choose one of the built-in topics.",
    )

    sample = TOPICS[selection]
    st.markdown("#### Brief topic summary")
    st.write(sample["summary"])
    st.caption(sample["reference"])
    if st.button("Use selected sample topic", type="primary"):
        handle_select_sample_topic(selection)

    st.divider()
    st.subheader("Upload your own learning file")
    uploaded_file = st.file_uploader(
        "Choose a TXT, Markdown, PDF, or DOCX file",
        type=["txt", "md", "pdf", "docx"],
        help="The extracted text stays in the current Streamlit session.",
    )
    if uploaded_file is not None:
        st.write(f"Selected file: **{uploaded_file.name}** · {uploaded_file.size:,} bytes")
    if st.button("Use uploaded file", type="primary"):
        handle_use_uploaded_file(uploaded_file)
    if st.session_state.custom_material_text:
        uploaded_material = build_uploaded_material(
            st.session_state.custom_material_name,
            st.session_state.custom_material_text,
        )
        st.markdown("#### Brief material summary")
        st.write(uploaded_material["summary"])
        with st.expander("Preview extracted material"):
            st.write(st.session_state.custom_material_text[:2_000])

    st.success(f"Current learning source: {st.session_state.learning_source_label}")


def render_consent_tab() -> None:
    """Present the study information and record voluntary informed consent."""
    st.subheader("Consent")
    st.write(
        "Participation is voluntary and will not affect your grades. You may stop at any time without "
        "penalty. This prototype records a pseudonymous participant code, assessment responses, completion "
        "information, questionnaire answers, and reflections."
    )
    st.write(
        "Do not enter your name, grades, passwords, credentials, or other private records. In a real study, "
        "only authorised researchers should access the data, and the data must be retained or deleted according "
        "to the approved research and data-management plan. Keep your participant code if you may need to request "
        "withdrawal before the approved deadline."
    )
    st.warning(
        "Prototype notice: ethics approval and an approved data-management plan are required before recruiting "
        "real participants."
    )

    if st.session_state.stage != "start":
        st.success("Consent was recorded before this session began.")
        return

    voluntary = st.checkbox(
        "I confirm that I meet the study eligibility criteria and am participating voluntarily.",
        key="consent_voluntary_checkbox",
    )
    data_consent = st.checkbox(
        "I understand the information above and consent to the described processing of my study data.",
        key="consent_data_checkbox",
    )
    if st.button("Record consent", type="primary"):
        handle_save_consent(voluntary, data_consent)
    if st.session_state.consent_confirmed:
        st.success("Consent recorded. Continue to the Study Workflow tab when ready.")


def render_study_settings_panel() -> None:
    """Set assessment length and academic level inside Study Workflow."""
    st.subheader("Assessment settings")
    if st.session_state.stage != "start":
        st.info(
            f"This session uses {st.session_state.question_count} questions in the pre-test and "
            f"{st.session_state.question_count} questions in the post-test for a "
            f"{st.session_state.academic_level.lower()} participant. Start another session to change it."
        )
        return
    options = [5, 10]
    selected_count = st.selectbox(
        "Number of questions per assessment",
        options,
        index=options.index(st.session_state.question_count),
        help="The same number is used for both the pre-test and post-test.",
    )
    if st.button("Apply question count", type="primary"):
        handle_set_question_count(selected_count)
    st.success(f"Current setting: {st.session_state.question_count} questions per assessment")

    st.selectbox(
        "Academic level",
        ["Undergraduate", "Graduate"],
        key="academic_level",
        help="This value is saved with the completed research record.",
    )
    st.success(f"Current academic level: {st.session_state.academic_level}")


def render_study_workflow() -> None:
    """Render the current stage of the participant workflow."""
    stage = st.session_state.stage

    if stage not in {"start", "complete"}:
        if st.button("← Back", key=f"back_{stage}"):
            handle_back()

    if stage == "start":
        st.subheader("Begin a session")
        render_study_settings_panel()
        st.divider()
        st.info(f"Learning source: **{st.session_state.learning_source_label}**")
        st.info(f"Assessment length: **{st.session_state.question_count} questions per test**")
        participant_code = st.text_input("Participant code", placeholder="Example: P-001")
        allocation = st.selectbox(
            "Study condition",
            ["Random assignment", "Guided AI", "Conventional Study"],
            help="Use random assignment for real research. Direct choices are for demonstrations.",
        )
        if st.button("Start study session", type="primary"):
            handle_start_session(participant_code, allocation)

    elif stage == "pretest":
        st.markdown('<div class="stage"><strong>Stage 1 of 4:</strong> Pre-test</div>', unsafe_allow_html=True)
        st.success(f"You have been assigned to: **{st.session_state.condition}**")
        pre_test, _ = current_assessments()
        st.write(f"These questions focus only on **{st.session_state.learning_source_label}**.")
        answers = render_test(pre_test, "pretest_form", "Submit pre-test")
        if answers is not None:
            handle_submit_pretest(pre_test, answers)

    elif stage == "pretest_review":
        st.markdown('<div class="stage"><strong>Stage 1 review:</strong> Score and response status</div>', unsafe_allow_html=True)
        pre_test, _ = current_assessments()
        render_pretest_review(pre_test, st.session_state.pre_answers)
        continue_label = (
            "I have reviewed my conventional materials — continue"
            if st.session_state.condition == "Conventional Study"
            else "Continue to Guided AI learning"
        )
        if st.button(continue_label, type="primary"):
            handle_continue_from_review()

    elif stage == "learning":
        st.markdown('<div class="stage"><strong>Stage 2 of 4:</strong> Learning activity</div>', unsafe_allow_html=True)
        material_label, material = current_learning_material()
        st.caption(f"Learning source: {material_label}")
        st.markdown("#### Brief summary")
        st.info(material["summary"])

        if st.session_state.condition == "Guided AI":
            pre_test, _ = current_assessments()
            render_guided_question_review(pre_test, st.session_state.pre_answers)
            with st.expander("Verification reference"):
                st.write(material["reference"])
                st.link_button(
                    material.get("learning_url_label", "Open related learning material"),
                    material.get("learning_url", "https://www.csfieldguide.org.nz/en/chapters/"),
                )
        else:
            st.subheader("Conventional study material")
            st.write(material["comparison_text"])
            st.info(
                "Use your conventional course notes, textbook, or instructor-provided material to deepen your understanding. "
                "This condition receives no adaptive hints or AI-generated feedback."
            )

        if st.button("Continue to post-test", type="primary"):
            handle_finish_learning()

    elif stage == "posttest":
        st.markdown('<div class="stage"><strong>Stage 3 of 4:</strong> Post-test</div>', unsafe_allow_html=True)
        _, post_test = current_assessments()
        st.write(f"These questions assess the same source: **{st.session_state.learning_source_label}**.")
        answers = render_test(post_test, "posttest_form", "Submit post-test")
        if answers is not None:
            handle_submit_posttest(post_test, answers)

    elif stage == "questionnaire":
        st.markdown('<div class="stage"><strong>Stage 4 of 4:</strong> Questionnaire and reflection</div>', unsafe_allow_html=True)
        with st.form("questionnaire_form"):
            questionnaire = {
                key: st.slider(label, 1, 5, 3, key=f"questionnaire_{key}")
                for key, label in QUESTIONNAIRE.items()
            }
            verified = st.checkbox("I checked important information against course materials.")
            reflection = st.text_area(
                "Reflection",
                placeholder="What helped? What was confusing? Did you notice privacy or dependence concerns?",
            )
            submitted = st.form_submit_button("Save completed study", type="primary")
        if submitted:
            handle_save_study(questionnaire, verified, reflection)

    elif stage == "complete":
        gain = st.session_state.post_score - st.session_state.pre_score
        st.success("The anonymous study record was saved.")
        first, second, third = st.columns(3)
        first.metric("Pre-test", f"{st.session_state.pre_score}/{st.session_state.test_maximum}")
        second.metric("Post-test", f"{st.session_state.post_score}/{st.session_state.test_maximum}")
        third.metric("Learning gain", f"{gain:+d}")
        if st.button("Start another session"):
            handle_reset_session()


def render_study_session() -> None:
    """Render Consent, Study Workflow, and Learning Source tabs."""
    st.markdown(
        '<div class="hero"><h1>Study Session</h1><p>Choose material, complete the learning activity, and save research evidence.</p></div>',
        unsafe_allow_html=True,
    )
    consent_tab, source_tab, workflow_tab = st.tabs(
        ["Consent", "Learning Source / Upload", "Study Workflow"]
    )
    with consent_tab:
        render_consent_tab()
    with source_tab:
        render_learning_source_tab()
    with workflow_tab:
        render_study_workflow()


def render_ancova_panel(result: dict) -> None:
    """Display the output returned by analysis.run_ancova()."""
    st.subheader("ANCOVA: baseline-adjusted learning outcome")
    st.code("post_percent ~ C(condition) + pre_percent", language="python")
    if not result.get("ready"):
        st.warning(result.get("reason", "ANCOVA is not ready."))
        return
    first, second, third, fourth = st.columns(4)
    first.metric("Adjusted difference (pp)", f"{result['adjusted_difference']:.3f}")
    second.metric("F statistic", f"{result['f_statistic']:.3f}")
    third.metric("p value", f"{result['p_value']:.4f}")
    fourth.metric("Partial η²", f"{result['partial_eta_squared']:.3f}")
    lower, upper = result["confidence_interval"]
    st.write(
        f"Adjusted percentage means at the overall baseline: Conventional Study **{result['adjusted_conventional_mean']:.2f}**, "
        f"Guided AI **{result['adjusted_ai_mean']:.2f}**. "
        f"The 95% confidence interval for the adjusted difference is **{lower:.3f} to {upper:.3f}**."
    )


def render_research_dashboard() -> None:
    """Render data controls, summaries, ANCOVA, questionnaire, and themes."""
    st.markdown(
        '<div class="hero"><h1>Research Dashboard</h1><p>Learning outcomes, perceptions, and qualitative concerns</p></div>',
        unsafe_allow_html=True,
    )

    control_one, control_two = st.columns(2)
    with control_one:
        if st.button("Load synthetic demonstration data", use_container_width=True):
            handle_load_demo_data()
            st.rerun()
    with control_two:
        if st.button("Clear all local records", use_container_width=True):
            handle_clear_records()
            st.rerun()

    records = load_records()
    frame = records_to_dataframe(records)
    synthetic_count = sum(record.get("synthetic", False) for record in records)
    if synthetic_count:
        st.warning(f"The dashboard includes {synthetic_count} synthetic records for demonstration only.")
    if frame.empty:
        st.info("No completed records yet. Complete a study session or load synthetic demonstration data.")
        return

    ancova_result = run_ancova(frame)
    mean_gain = float(frame["gain_percent"].mean())
    verification_rate = float(frame["verified"].mean() * 100)
    first, second, third, fourth = st.columns(4)
    first.metric("Completed records", len(frame))
    second.metric("Mean learning gain", f"{mean_gain:.2f} pp")
    third.metric("Verification rate", f"{verification_rate:.1f}%")
    fourth.metric(
        "Adjusted group difference",
        f"{ancova_result['adjusted_difference']:.2f}" if ancova_result.get("ready") else "Not ready",
    )

    st.subheader("Descriptive group results")
    summary = descriptive_summary(frame)
    st.dataframe(summary, use_container_width=True, hide_index=True)
    if not summary.empty:
        chart = summary.set_index("condition")[["pre_mean", "post_mean"]]
        st.bar_chart(chart)
    st.caption("Scores are displayed as percentages so 5- and 10-question sessions remain comparable.")

    render_ancova_panel(ancova_result)

    left, right = st.columns(2)
    with left:
        st.subheader("Questionnaire summary")
        st.dataframe(questionnaire_summary(frame), use_container_width=True, hide_index=True)
    with right:
        st.subheader("Provisional thematic coding")
        st.dataframe(code_themes(records), use_container_width=True, hide_index=True)
        st.caption("Keyword-assisted themes are provisional and require researcher review.")

    st.subheader("Research records")
    st.dataframe(frame, use_container_width=True, hide_index=True)
    st.download_button(
        "Download records as CSV",
        data=records_to_csv(frame),
        file_name="learning_assistant_research_records.csv",
        mime="text/csv",
    )

    with st.expander("Interpretation and assumption reminder"):
        st.write(
            "ANCOVA is appropriate for comparing post-test scores while controlling for pre-test differences. "
            "For real findings, check linearity, independence, similar regression slopes, residual behaviour, "
            "measurement quality, and sample adequacy. Synthetic data are never research findings."
        )


initialize_session_state()

st.sidebar.title("Prototype navigation")
page = st.sidebar.radio("Open page", ["Study Session", "Research Dashboard"])
st.sidebar.divider()
st.sidebar.caption("All interface and processing code is Python. See CODE_GUIDE.md for exact function pointers.")

if page == "Study Session":
    render_study_session()
else:
    render_research_dashboard()
