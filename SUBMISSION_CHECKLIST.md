# 📋 Submission Checklist — Rooman AI Agent Challenge

## Repository Setup
- [ ] GitHub repository created *(Manual action required by applicant)*
- [ ] Code pushed to GitHub *(Manual action required by applicant)*
- [ ] Repository set to public *(Manual action required by applicant)*

## Code & Dependencies
- [x] `requirements.txt` added with all verified dependencies
- [x] All Python files present and functional (`src/`, `app.py`, `main.py`)
- [x] Code is well-documented with docstrings and type annotations
- [x] No hardcoded paths, API keys, or secrets committed

## Documentation
- [x] `README.md` completed with all 20+ required sections
- [x] `docs/challenge_report.md` completed with full methodology
- [x] `docs/architecture.md` completed with Mermaid architecture diagrams
- [x] `docs/test_report.md` completed with 18 passed test cases
- [x] Scoring formula documented and mathematically justified
- [x] Tradeoffs explained across 6 key architectural dimensions

## Sample Data
- [x] Sample job description included (`sample_data/job_description.txt`)
- [x] 10 sample resumes included (`sample_data/resumes/`)
- [x] Resumes cover varying skill levels (Excellent, Good, Average, Below Avg, Weak)

## Output
- [x] `rankings.csv` generated successfully
- [x] `rankings.json` generated successfully
- [x] SQLite database generated (`database/screening.db`)

## Functionality
- [x] Streamlit app runs without errors (`py -3 -m streamlit run app.py`)
- [x] CLI mode works with sample data (`py -3 main.py --jd ... --resumes ...`)
- [x] PDF parsing implemented (`pdfplumber` + `PyPDF2` fallback)
- [x] DOCX parsing implemented (`python-docx`)
- [x] TXT parsing implemented (UTF-8 + latin-1 fallback)
- [x] Skill extraction implemented (60+ predefined technical dictionary)
- [x] Education extraction implemented (degrees & field relevance)
- [x] Experience extraction implemented (years & bracket mapping)
- [x] Dual NLP similarity implemented (TF-IDF + `all-MiniLM-L6-v2` embeddings)
- [x] Candidate scoring calculated using exact weighted formula
- [x] Rankings correctly ordered from highest score to lowest score
- [x] Natural language reasoning generated per candidate
- [x] Database stores and retrieves candidates & sessions
- [x] Export produces valid CSV and JSON
- [x] All Plotly charts render correctly
- [x] Unit tests pass (`py -3 -m unittest discover tests`)

## Final Steps
- [x] Project runs successfully from README instructions
- [ ] Public GitHub link verified and accessible *(Manual action required by applicant)*
- [ ] Final commit made before deadline *(Manual action required by applicant)*
