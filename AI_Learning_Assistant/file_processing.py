"""Extract and prepare user-provided learning materials.

Supported uploads: TXT, Markdown, PDF, and DOCX. PDF and DOCX packages are
imported only when those formats are used, which keeps ordinary startup fast.
"""

from __future__ import annotations

from collections import Counter
from io import BytesIO
from pathlib import Path
import re


MAX_MATERIAL_CHARACTERS = 60_000
STOP_WORDS = {
    "about", "after", "again", "also", "because", "been", "before", "being",
    "between", "could", "does", "each", "from", "have", "into", "more", "most",
    "other", "should", "some", "such", "than", "that", "their", "there", "these",
    "they", "this", "through", "using", "very", "what", "when", "where", "which",
    "while", "with", "would", "your",
}


def clean_text(text: str) -> str:
    """Normalize whitespace and limit the material stored in session state."""
    normalized = re.sub(r"\s+", " ", text or "").strip()
    return normalized[:MAX_MATERIAL_CHARACTERS]


def extract_uploaded_text(uploaded_file) -> str:
    """Extract readable text from a Streamlit UploadedFile object."""
    filename = uploaded_file.name
    extension = Path(filename).suffix.lower()
    file_bytes = uploaded_file.getvalue()

    if extension in {".txt", ".md"}:
        text = file_bytes.decode("utf-8", errors="replace")
    elif extension == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(file_bytes))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif extension == ".docx":
        from docx import Document

        document = Document(BytesIO(file_bytes))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    else:
        raise ValueError("Unsupported file. Upload TXT, MD, PDF, or DOCX.")

    text = clean_text(text)
    if len(text) < 80:
        raise ValueError("The file does not contain enough extractable text for a learning activity.")
    if len(extract_key_terms(text, limit=5)) < 5:
        raise ValueError("The file needs at least five identifiable key terms to create topic-specific tests.")
    return text


def extract_key_terms(text: str, limit: int = 10) -> list[str]:
    """Return frequent meaningful words used for transparent feedback checks."""
    words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{3,}", text.lower())
    useful_words = [word for word in words if word not in STOP_WORDS]
    return [word for word, _ in Counter(useful_words).most_common(limit)]


def build_uploaded_material(filename: str, text: str) -> dict:
    """Convert uploaded text into the same structure used by sample topics."""
    key_terms = extract_key_terms(text)
    preview = text[:2_400]
    sentences = [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", text) if sentence.strip()]
    summary = " ".join(sentences[:3])[:650]
    displayed_terms = ", ".join(key_terms[:5]) or "the central concepts"
    return {
        "summary": summary + ("…" if len(" ".join(sentences[:3])) > 650 else ""),
        "learning_url": "https://www.csfieldguide.org.nz/en/chapters/",
        "learning_url_label": "Computer Science Field Guide — Related Chapters",
        "challenge": f"Using {filename}, explain the main idea and connect at least two supporting points.",
        "accepted_terms": key_terms[:3],
        "reasoning_terms": key_terms[3:10] or key_terms,
        "hints": [
            "Identify the central claim or concept before adding details.",
            f"Look for relationships among these recurring terms: {displayed_terms}.",
            "Structure the response as main idea → supporting evidence → conclusion.",
        ],
        "explanation": "A strong response identifies the central concept, supports it with accurate details from the file, and explains how the details relate.",
        "reference": f"Uploaded learning source: {filename}. Verify your response against the original file text.",
        "comparison_text": preview,
    }


def build_uploaded_assessments(
    filename: str,
    text: str,
    question_count: int = 5,
) -> tuple[list[dict], list[dict]]:
    """Create the requested number of mixed-format parallel questions."""
    key_terms = extract_key_terms(text, limit=max(10, question_count))
    if len(key_terms) < question_count:
        raise ValueError(
            f"This file provides {len(key_terms)} distinct key terms, but {question_count} questions were selected. "
            "Choose 5 questions or upload a more detailed file."
        )
    sentences = [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", text) if sentence.strip()]
    pre_test = []
    post_test = []

    pre_pattern = ["true_false", "multiple_choice", "fill_gap", "multiple_choice", "fill_gap"]
    post_pattern = ["multiple_choice", "fill_gap", "true_false", "fill_gap", "multiple_choice"]

    for serial_index in range(question_count):
        answer = key_terms[serial_index]
        source_sentence = next(
            (sentence for sentence in sentences if re.search(rf"\b{re.escape(answer)}\b", sentence, flags=re.IGNORECASE)),
            f"The uploaded material identifies {answer} as an important topic.",
        )
        cloze = re.sub(
            rf"\b{re.escape(answer)}\b",
            "_____",
            source_sentence,
            count=1,
            flags=re.IGNORECASE,
        )[:320]
        distractors = [term for term in key_terms if term != answer][:3]
        term_options = [answer, *distractors]
        rotation = serial_index % len(term_options)
        term_options = term_options[rotation:] + term_options[:rotation]
        false_sentence = re.sub(
            rf"\b{re.escape(answer)}\b",
            distractors[0],
            source_sentence,
            count=1,
            flags=re.IGNORECASE,
        )
        common = {
            "hint": (
                f"Look for the part of {filename} that discusses '{answer}'. Compare the wording in each "
                "option with the surrounding sentence before choosing."
            ),
            "study_guidance": (
                f"The source explains this question with the statement: {source_sentence} "
                f"Restate how '{answer}' is used, then identify which altered wording changes the source's meaning."
            ),
            "reference": f"Uploaded source: {filename}. Relevant excerpt: {source_sentence[:260]}",
            "explanation": source_sentence,
        }

        statement_options = [source_sentence, false_sentence]
        for other_term in distractors[1:]:
            statement_options.append(
                re.sub(
                    rf"\b{re.escape(answer)}\b",
                    other_term,
                    source_sentence,
                    count=1,
                    flags=re.IGNORECASE,
                )
            )

        def build_item(question_format: str, post_form: bool) -> dict:
            if question_format == "true_false":
                use_true = (serial_index + int(post_form)) % 2 == 0
                statement = source_sentence if use_true else false_sentence
                return {
                    **common,
                    "question_type": "True or false",
                    "question": f"True or false according to {filename} (focus: {answer}): {statement}",
                    "options": ["True", "False"],
                    "answer": "True" if use_true else "False",
                }
            if question_format == "multiple_choice":
                options = statement_options[:4]
                option_rotation = (serial_index + int(post_form)) % len(options)
                options = options[option_rotation:] + options[:option_rotation]
                return {
                    **common,
                    "question_type": "Multiple choice",
                    "question": f"Which statement correctly uses '{answer}' as it appears in {filename}?",
                    "options": options,
                    "answer": source_sentence,
                }
            options = list(reversed(term_options)) if post_form else term_options
            return {
                **common,
                "hint": (
                    f"Read the full sentence from {filename} and use the words around the blank. "
                    "Choose the term that preserves the sentence's original meaning."
                ),
                "question_type": "Fill in the gap",
                "question": f"Fill in the gap: {cloze}",
                "options": options,
                "answer": answer,
            }

        cycle = serial_index // 5
        pre_format = pre_pattern[(serial_index + cycle) % len(pre_pattern)]
        post_format = post_pattern[(serial_index + cycle) % len(post_pattern)]
        pre_test.append(build_item(pre_format, False))
        post_test.append(build_item(post_format, True))
    return pre_test, post_test
