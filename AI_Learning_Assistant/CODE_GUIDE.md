# Code Guide: What Controls Each Feature

This guide provides direct pointers to the Python code controlling the website.

## Application entry point

Run `python run.py`. The launcher starts Streamlit with `app.py`; `app.py` initializes session state, shows the sidebar navigation, and calls either `render_study_session()` or `render_research_dashboard()`.

## Button-to-function map

| Visible button | Python handler | Supporting code | Result |
|---|---|---|---|
| Start study session | `app.py → handle_start_session()` | `initialize_session_state()` | Validates the code, allocates the group, opens pre-test. |
| Use selected sample topic | `app.py → handle_select_sample_topic()` | `content.py → TOPICS` | Selects one of the built-in computer-science learning activities. |
| Use uploaded file | `app.py → handle_use_uploaded_file()` | `file_processing.py → extract_uploaded_text()` | Extracts TXT, MD, PDF, or DOCX text and makes it the learning source. |
| Apply question count | `app.py → handle_set_question_count()` | `current_assessments()` | Uses 5 or 10 questions in both forms. |
| Record consent | `app.py → handle_save_consent()` | `render_consent_tab()` | Requires both consent statements before a session can begin. |
| Submit pre-test | `app.py → handle_submit_pretest()` | `current_assessments()` and `score_test()` | Scores the selected 5 or 10 questions from the active source. |
| Continue to learning activity | `app.py → handle_continue_from_review()` | `render_pretest_review()` | Opens the assigned learning condition after the score and response-status review. |
| Continue to post-test | `app.py → handle_finish_learning()` | Session-state stage change | Ends learning and opens post-test. |
| Submit post-test | `app.py → handle_submit_posttest()` | `current_assessments()` and `score_test()` | Scores the parallel form with the same selected length. |
| Save completed study | `app.py → handle_save_study()` | `storage.append_record()` | Creates and saves one anonymous research record. |
| Start another session | `app.py → handle_reset_session()` | `reset_session_values()` | Clears only the current participant session. |
| ← Back | `app.py → handle_back()` | `st.session_state.stage` | Returns to the preceding unsaved workflow stage. |
| Load synthetic demonstration data | `app.py → handle_load_demo_data()` | `analysis.generate_demo_records()` | Loads 40 labelled fictional records. |
| Clear all local records | `app.py → handle_clear_records()` | `storage.clear_records()` | Clears the local JSON dataset. |
| Download records as CSV | `app.py → st.download_button()` | `analysis.records_to_csv()` | Downloads the analysis-ready table. |

## Study Session UI

`render_study_session()` creates three tabs in this order: **Consent**, **Learning Source / Upload**, and **Study Workflow**. `render_consent_tab()` displays the study information and records voluntary consent. `render_learning_source_tab()` controls the topic dropdown and separate file uploader. `render_study_settings_panel()` lists the 5/10-question control followed directly by the academic-level control inside Assessment Settings. The academic-level options are Undergraduate and Graduate. `render_study_workflow()` chooses the participant interface using `st.session_state.stage`:

- `start`: participant code and allocation.
- `pretest`: baseline questions.
- `pretest_review`: overall score plus each question, selected answer, and Correct/Incorrect status; no corrections are shown.
- `learning`: Guided AI review or Conventional Study material.
- `posttest`: parallel outcome questions.
- `questionnaire`: perceptions, verification, and reflection.
- `complete`: individual scores and reset button.

`render_test()` is reused for both tests, preventing duplicated interface code. Neither study condition receives hints during the pre-test or post-test; detailed Guided AI support begins only in the learning stage.

## Guided AI review

`render_guided_question_review()` reviews every pre-test question during the Guided AI learning stage. It provides corrections, explanations, question-specific study guidance, and source references. The external learning website appears only inside the separate **Verification reference** expander.

`current_assessments()` ensures that both tests follow the active learning source. Built-in topics use `content.py → build_sample_assessments()`. Uploaded files use `file_processing.py → build_uploaded_assessments()` to create 5 or 10 parallel questions from extracted sentences and key terms. Both builders mix multiple choice, fill-in-the-gap selection, and true/false formats.

The Guided AI learning stage calls `render_guided_question_review()` to review every pre-test item with the learner. Conventional Study participants receive the same score screen but use conventional notes, textbooks, or instructor resources instead of adaptive feedback.

## Uploaded learning materials

`file_processing.py` controls custom learning files:

- `extract_uploaded_text()` supports TXT, Markdown, PDF, and DOCX.
- `clean_text()` normalizes whitespace and applies a 60,000-character safety limit.
- `extract_key_terms()` identifies frequent meaningful terms.
- `build_uploaded_material()` creates the summary, reference, and conventional-study text.
- `build_uploaded_assessments()` creates the selected 5 or 10 mixed-format source-specific questions for both forms.

## Question provenance and knowledge source

The prototype does not call an external question-generation API.

- Built-in questions are manually curated from the facts, summaries, hints, and references stored in `content.py`.
- Uploaded-file questions are generated locally from sentences and frequent key terms extracted by `file_processing.py`.
- No OpenAI, Gemini, Claude, Wikipedia, or web-search service is used.
- `render_pretest_review()` shows only the selected answer and Correct/Incorrect status; it does not disclose corrections.

The file text remains in Streamlit session state and is not written into the research record. The record stores only the source name and source type.

## ANCOVA

`analysis.py → run_ancova()` fits this model directly with NumPy matrix operations and uses SciPy for the F and t probability distributions:

```python
post_percent ~ C(condition) + pre_percent
```

- `post_percent` is the dependent variable.
- `condition` is Guided AI or Conventional Study.
- `pre_percent` is the baseline covariate.

The function returns:

- adjusted group difference;
- adjusted group means at the overall pre-test mean;
- F statistic;
- p value;
- 95% confidence interval;
- partial eta-squared;
- model R-squared.

`app.py → render_ancova_panel()` controls how these results appear on the dashboard.

## Other analysis functions

| Function | Output |
|---|---|
| `records_to_dataframe()` | Converts nested JSON records into a flat pandas table. |
| `descriptive_summary()` | Group n, means, SDs, mean gain, and median gain. |
| `questionnaire_summary()` | Questionnaire n, mean, and median. |
| `code_themes()` | Transparent keyword-assisted provisional theme counts and examples. |
| `generate_demo_records()` | Reproducible synthetic data for presentation only. |
| `records_to_csv()` | UTF-8 CSV bytes used by the download button. |

## Data storage

`storage.py` stores completed sessions in `data/study_records.json`:

- `ensure_storage()` creates the local data file.
- `load_records()` reads it.
- `save_records()` replaces it.
- `append_record()` adds one session.
- `clear_records()` empties it.

For a real study, replace this file storage with an institutionally approved database and access-control process.
