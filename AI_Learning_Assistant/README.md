# Simplified AI Personalized Learning Assistant

This is a deliberately small Python prototype with only two interfaces:

1. **Study Session** — sample-topic or file-based learning, pre-test, Guided AI or Conventional Study learning, post-test, questionnaire, and record saving.
2. **Research Dashboard** — descriptive statistics, ANCOVA, questionnaire summaries, provisional themes, records, and CSV download.

The application is written entirely in Python using Streamlit. There is no JavaScript application code and no external AI API.

The selected learning source controls the brief summary, Guided AI question review, conventional-study text, pre-test, and post-test. Every form mixes multiple choice, fill-in-the-gap selection, and true/false.

The Study Session tabs appear in this order: **Consent**, **Learning Source / Upload**, then **Study Workflow**. Inside Assessment Settings, academic level appears directly below the assessment-length control rather than in a separate tab. The Study Workflow also includes the participant code and study-condition allocation. Each built-in topic contains ten distinct question areas, so questions are not repeated within a form. Pre-tests do not provide hints. Stage 1 shows the overall score and marks every response Correct or Incorrect without revealing corrections. The later Guided AI learning activity provides detailed question-specific review, while Conventional Study participants use their normal notes, textbooks, or instructor materials.

A Back button is available throughout the active workflow. In Colab, the temporary Google proxy address is hidden behind an **Open AI-Personalized Learning Assistant** button; Google still controls the underlying address.

Dashboard comparisons and ANCOVA use percentage scores so 5- and 10-question sessions remain comparable.

## Run the application

```bash
python -m venv .venv
```

Activate the environment, then run:

```bash
pip install -r requirements.txt
python run.py
```

Streamlit will normally open `http://localhost:8501`.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Complete UI, session workflow, and every button handler. |
| `run.py` | Starts the local Streamlit website with one Python command. |
| `analysis.py` | Descriptive statistics, ANCOVA, questionnaire summaries, thematic coding, demo data, and CSV generation. |
| `content.py` | Test questions, topics, hints, questionnaire items, and qualitative coding patterns. |
| `file_processing.py` | Extracts TXT, Markdown, PDF, or DOCX text and prepares it as a learning activity. |
| `storage.py` | Local JSON loading, saving, appending, and clearing. |
| `CODE_GUIDE.md` | Exact feature and button pointers. |
| `requirements.txt` | Python packages required to run the website. |

## Important research note

The Guided AI review is a transparent rule-based prototype. This makes its explanations reproducible and suitable for demonstrating the research design. It should not be described as a production generative-AI system. Real participant recruitment still requires ethics approval and an approved data-management plan.

Built-in questions are manually curated in `content.py`. Uploaded-file questions are generated locally from extracted sentences and key terms in `file_processing.py`. The prototype does not use an external question bank, web search, or generative-AI API.

Uploaded learning files are processed inside the running Streamlit session. The prototype stores the source filename in a completed record, but it does not save the uploaded file contents to the research JSON file.

The user interface does not display developer-code captions below its buttons. Technical pointers remain available separately in `CODE_GUIDE.md`.
