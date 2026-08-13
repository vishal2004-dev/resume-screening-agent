# 🎯 AI Resume Screening Agent

**Badges**:
- Python 3.11+
- Streamlit
- License: MIT

## 📋 Project Overview
- Built for the Rooman Technologies 24-Hour AI Agent Challenge
- An intelligent resume screening agent that uses dual NLP engines (TF-IDF + Sentence Transformers) to match candidates against job descriptions
- Ranks candidates, provides explanations, exports results

## 🏗️ Architecture
```mermaid
graph TD
    A[Input Layer<br>JD + Resumes] --> B[Parsing Layer<br>PDF/DOCX/TXT]
    B --> C[Extraction Layer<br>Name, Email, Skills, Edu, Exp]
    C --> D[Scoring Layer]
    D --> E[Ranking Layer]
    E --> F[Output Layer]
    
    subgraph "Scoring Layer Components"
    D1[TF-IDF Match]
    D2[Semantic Match]
    D3[Skill Match]
    D4[Education Match]
    end
    
    D --> D1 & D2 & D3 & D4
    
    subgraph "Output Formats"
    F1[Dashboard UI]
    F2[CSV Export]
    F3[JSON Export]
    F4[SQLite DB]
    end
    
    F --> F1 & F2 & F3 & F4
```

## ✨ Features

### Parsing
- **Multi-format Support**: Process PDF, DOCX, and TXT files natively.
- **Robust Text Extraction**: Handles complex layouts and formatting.

### NLP & Extraction
- **Named Entity Recognition**: Accurately extracts names, emails, and phone numbers.
- **Skill Extraction**: Identifies technical and soft skills using predefined dictionaries and NLP.
- **Experience Parsing**: Understands years of experience and educational background.

### Scoring
- **Dual Engine Matching**: Uses both TF-IDF for keyword matching and Sentence Transformers for semantic understanding.
- **Weighted Scoring**: Configurable weights for different criteria (skills, experience, semantics).
- **Explainable AI**: Generates reasoning for why a candidate received a specific score.

### UI & UX
- **Streamlit Dashboard**: Interactive web interface for uploading files and viewing results.
- **Progress Tracking**: Real-time feedback during processing.
- **Interactive Tables**: Sort, filter, and search through candidate rankings.

### Export & Analytics
- **Multiple Formats**: Export results to CSV or JSON.
- **Database Storage**: SQLite integration for session persistence.
- **Summary Statistics**: View overall metrics for each screening session.

## 🔧 Tech Stack

| Technology | Purpose |
|------------|---------|
| Python 3.11 | Core language |
| Streamlit | Web dashboard interface |
| spaCy | Named Entity Recognition & text processing |
| Sentence Transformers | Semantic matching (BERT-based) |
| scikit-learn | TF-IDF vectorization |
| PyPDF2 | PDF parsing |
| python-docx | DOCX parsing |
| SQLite | Persistent storage |
| Pandas | Data manipulation and CSV export |

## 📁 Folder Structure
```text
resume-screening-agent/
├── app.py                 # Streamlit dashboard entry point
├── main.py                # CLI entry point
├── requirements.txt       # Project dependencies
├── README.md              # Project documentation
├── data/
│   ├── resumes/           # Sample resumes
│   └── jd/                # Sample job descriptions
├── src/                   # Source code
│   ├── __init__.py
│   ├── parser.py          # File parsing logic
│   ├── extractor.py       # Information extraction
│   ├── scorer.py          # Scoring and matching algorithms
│   ├── ranker.py          # Candidate ranking
│   ├── exporter.py        # Output formatting
│   ├── database.py        # SQLite interactions
│   └── utils.py           # Helper functions
└── tests/                 # Unit tests
```

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/resume-screening-agent.git
cd resume-screening-agent

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## 📖 How to Run

### Streamlit Dashboard
```bash
streamlit run app.py
```

### CLI Mode
```bash
python main.py --jd sample_data/job_description.txt --resumes sample_data/resumes/
```

## 📊 Scoring Formula

The overall score is a weighted sum of four components:

**Final Score = (W1 × Semantic) + (W2 × Keyword) + (W3 × Skills) + (W4 × Education)**

| Component | Weight | Justification |
|-----------|--------|---------------|
| Semantic Match | 40% | Captures the intent and meaning behind the text, beyond exact keywords. |
| Skill Match | 30% | Hard skills are often non-negotiable for technical roles. |
| Keyword Match (TF-IDF) | 20% | Ensures specific industry terms and requirements are present. |
| Education Match | 10% | Important but usually secondary to actual skills and experience. |

## 🧠 NLP Methodology

We employ a hybrid NLP approach to maximize accuracy and robustness.

### TF-IDF (Term Frequency-Inverse Document Frequency)
- **Pros**: Fast, excellent for exact keyword matching, highlights unique terms.
- **Cons**: Cannot understand context or synonyms.

### Sentence Transformers (Semantic Search)
- **Pros**: Understands context, handles synonyms and phrasing variations (e.g., "software engineer" vs "developer").
- **Cons**: Computationally heavier.

### Why use both?
Using both allows the system to catch exact required keywords (like specific tools or frameworks) while also understanding the general fit of a candidate's experience, providing a more human-like evaluation.

| Feature | TF-IDF | Sentence Transformers | Hybrid Approach |
|---------|--------|-----------------------|-----------------|
| Speed | High | Medium | Medium |
| Exact Match | Excellent | Good | Excellent |
| Context | Poor | Excellent | Excellent |

## ⚖️ Tradeoffs & Design Decisions

1. **TF-IDF vs Pure Semantic**: We chose a hybrid approach. Pure semantic search sometimes misses specific, crucial keywords (like "React" or "Docker"), while TF-IDF misses contextual fit. The combination provides the best of both worlds.
2. **Weighted Scoring**: The weights (40% semantic, 30% skills, etc.) prioritize actual ability and fit over formal education, which aligns with modern hiring practices for technical roles.
3. **Local vs Cloud Models**: We opted for local models (`all-MiniLM-L6-v2`) instead of OpenAI/Cloud APIs to ensure candidate data privacy and eliminate recurring API costs.
4. **SQLite vs PostgreSQL**: For a hackathon/challenge, SQLite offers zero-configuration setup while still providing SQL capabilities, making it easier for evaluators to run the project.
5. **Predefined Skills Dict vs ML Extraction**: We use a hybrid of predefined dictionaries and NER for skill extraction to ensure high reliability for common skills while still catching new ones.
6. **Processing Speed vs Accuracy**: We selected `all-MiniLM-L6-v2` as our transformer model because it offers an excellent balance—it's fast enough to run on CPU while maintaining high semantic accuracy.

## 📈 Sample Output

```text
╔══════════════════════════════════════════════════════════════════════╗
║                     SCREENING RESULTS                              ║
╠══════╦══════════════════╦═══════════╦══════════════════════════════╣
║ Rank ║ Name             ║ Score     ║ Recommendation               ║
╠══════╬══════════════════╬═══════════╬══════════════════════════════╣
║  1   ║ Priya Sharma     ║ 87.42     ║ Strongly Recommended         ║
║  2   ║ Rahul Verma      ║ 82.15     ║ Strongly Recommended         ║
╚══════╩══════════════════╩═══════════╩══════════════════════════════╝
```

**Example Reasoning:**
> "Candidate Priya Sharma strongly matches the JD requirements. High semantic overlap (0.85) indicates relevant experience. Matches 12/15 required skills including Python, React, and AWS."

## 🔮 Future Improvements

- **Multi-language Support**: Screen resumes in languages other than English.
- **Resume Parsing Improvements**: Better handling of complex multi-column layouts.
- **LLM Integration**: Use local LLMs (like Llama 3) for deep qualitative analysis of experience.
- **API Endpoint**: Expose functionality as a REST API using FastAPI.
- **Batch Processing**: Background workers (Celery/Redis) for processing thousands of resumes.
- **A/B Testing**: UI for comparing different weight configurations side-by-side.
- **Custom Weights UI**: Let recruiters adjust scoring weights dynamically.
- **Resume Feedback**: Automatically generate improvement suggestions for rejected candidates.

## 🧪 Testing

Run the test suite using pytest:
```bash
pytest tests/
```
Tests cover parser accuracy, scorer logic, and database operations.

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👤 Author

[Your Name / Team Name]
