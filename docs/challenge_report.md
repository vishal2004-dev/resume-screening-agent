# Rooman AI Agent Challenge Report: Resume Screening Agent

## 1. Problem Statement

The modern recruitment process faces a significant bottleneck during the initial resume screening phase. Recruiters often receive hundreds or thousands of applications for a single job posting. This volume creates several critical challenges:

- **Volume Problem**: Human recruiters cannot thoroughly read and evaluate every resume submitted for high-volume roles, leading to qualified candidates being overlooked simply because they applied late or their resume didn't immediately catch the eye.
- **Time Inefficiency**: Manual screening is highly time-consuming, taking valuable hours away from interviewing and engaging with candidates.
- **Bias and Inconsistency**: Human evaluators are susceptible to unconscious biases (name, gender, university prestige) and fatigue. The same resume might be evaluated differently depending on what time of day it is reviewed.
- **Need for Automated, Objective Screening**: To solve these issues, there is a clear need for an automated system capable of objectively, consistently, and rapidly screening resumes against a given job description based strictly on merit and semantic match.

## 2. Approach

Our approach to solving this problem centers around an end-to-end pipeline design with the following core philosophies:

- **Dual NLP Engine Strategy**: We employ a hybrid approach combining traditional statistical methods (TF-IDF) with modern deep learning semantic embeddings (Sentence Transformers). This ensures we capture both exact keyword matches (crucial for specific tools/frameworks) and conceptual alignment.
- **Modular Architecture**: The system is built with distinct modules for parsing, extracting, embedding, scoring, and storing. This separation of concerns ensures high maintainability and allows individual components to be upgraded without rewriting the whole pipeline.
- **Explainability First**: Instead of just outputting a black-box score, the system provides a detailed breakdown of *why* a candidate scored the way they did, separating the score into semantic, keyword, skill, and education components.

## 3. Architecture

The Resume Screening Agent is composed of several key modules working in tandem:

- **Document Parser**: Handles ingestion of various file formats (PDF, DOCX, TXT) and normalizes the text.
- **Information Extractor**: Uses heuristics and dictionary-matching to pull out specific entities like names, emails, phones, skills, and education levels.
- **Embedding Engine**: Converts the raw text of both the resume and the job description into dense numerical vectors for comparison.
- **Scoring Engine**: Applies the weighted formula across multiple similarity metrics to produce a final ranking score.
- **Storage Layer**: Uses SQLite to persist candidates, extracted features, and scores, enabling quick retrieval and export.
- **User Interface**: A Streamlit application provides an interactive dashboard for recruiters to upload files and view results.

### Architecture Data Flow
```mermaid
graph TD
    JD[Job Description] --> PE[Parsing Engine]
    R[Resumes PDF/DOCX] --> PE
    
    PE --> Ext[Extraction Engine]
    Ext -->|Skills/Education| SE[Scoring Engine]
    
    PE --> NlpEng[NLP Engine]
    NlpEng --> |TF-IDF Vectors| Sim[Similarity Computation]
    NlpEng --> |Sentence Embeddings| Sim
    
    Sim --> SE
    SE --> DB[(SQLite Database)]
    DB --> UI[Streamlit Dashboard / CSV Export]
```

## 4. NLP Methodology

To achieve accurate matching, we use a hybrid NLP strategy.

### TF-IDF (Term Frequency-Inverse Document Frequency)
- **How it works**: Converts text into numerical vectors based on word importance. It gives high weight to terms that appear frequently in a document but rarely across the whole corpus.
- **Pros**: Fast, highly interpretable, requires no external model downloads, and is excellent at catching exact tool/technology names.
- **Cons**: Does not understand context, treats words independently (bag-of-words), and completely misses synonyms (e.g., "ReactJS" vs "React.js").
- **Implementation**: Uses `scikit-learn`'s `TfidfVectorizer` with English stop words, unigrams and bigrams, limited to a maximum of 5000 features.

### Sentence Transformers (all-MiniLM-L6-v2)
- **How it works**: Generates dense 384-dimensional embeddings that capture the deep semantic meaning of a text block.
- **Pros**: Understands context, naturally captures synonyms and paraphrasing (e.g., understands that an "ML engineer" is highly similar to a "machine learning developer"), and offers state-of-the-art accuracy for semantic similarity tasks.
- **Cons**: Requires a model download (~80MB), is computationally heavier and slower than TF-IDF, and produces less interpretable dense vectors.
- **Implementation**: Uses the `sentence-transformers` library, computing cosine similarity between the job description embeddings and resume embeddings.

### Why Both?
Using only TF-IDF means missing candidates who use different terminology. Using only Semantic models can result in missing specific hard requirements (like a specific programming language). By combining both, we ensure robust performance: TF-IDF acts as a precise keyword filter, while the Semantic model acts as a conceptual safety net.

## 5. Scoring Formula

The system ranks candidates based on the following weighted formula:

```text
Final Score = (0.50 × Semantic) + (0.25 × TF-IDF) + (0.15 × Skill Match) + (0.10 × Education) × 100
```

### Weight Justification:
| Component | Weight | Rationale |
|-----------|--------|-----------|
| Semantic Similarity | 50% | The best overall measure of relevance; captures the context and holistic fit. |
| TF-IDF Similarity | 25% | Ensures specific keywords, tools, and jargon explicitly mentioned in the JD are present. |
| Skill Match | 15% | Direct verification of required technical skills extracted via dictionary matching. |
| Education Match | 10% | Important for baseline qualifications, but not as critical as actual skills/experience for most tech roles. |

## 6. Tradeoffs

During development, several engineering decisions were made, balancing performance, usability, and complexity:

| Decision | Alternative | Why This Choice |
|----------|------------|----------------|
| Local models vs API | OpenAI/Claude API | Privacy (no data leaves the machine), no API costs, works offline, and avoids rate limits. |
| Predefined skills dict vs NER | spaCy NER for skill extraction | More reliable, produces zero false positives for known skills, highly controllable via dictionary updates. |
| SQLite vs PostgreSQL | Full RDBMS | Zero setup required, highly portable, more than sufficient for a single-user screening tool. |
| Streamlit vs Flask/React | Full web stack | Enables rapid UI development, is Python-native, and is excellent for building data/ML tool demos quickly. |
| Weighted scoring vs ML ranking | Learning-to-rank model | Highly interpretable, transparent, requires zero training data, and allows easy weight tuning. |
| Word boundary matching vs regex | Simple substring matching | Avoids false positive skill matches (e.g., matching 'R' in the word 'React' or 'Director'). |

## 7. Limitations

While highly effective, the current system has known limitations:
- **Skills Extraction**: Depends on a predefined dictionary. It may miss newly emerged or highly niche skills not yet in the knowledge base.
- **Entity Extraction**: Name extraction relies on heuristics (e.g., first non-empty lines) and may fail on heavily stylized or non-standard resume formats.
- **Format Support**: No support for image-based or scanned PDFs (requires OCR which is currently unimplemented).
- **Language**: Single-language support (English only).
- **Feedback Loop**: The system currently does not learn from a recruiter's accept/reject decisions.
- **Experience**: Experience estimation (years of experience) is approximate and difficult to extract reliably from unstructured text.

## 8. Future Enhancements

To evolve this prototype into an enterprise-ready ATS component, the following features are planned:
- **OCR Integration**: Integrate Tesseract to process scanned PDFs and image-based resumes.
- **Multi-language Support**: Upgrade the transformer model to a multilingual variant (e.g., `paraphrase-multilingual-MiniLM-L12-v2`).
- **LLM-powered Reasoning**: Optional integration with local LLMs (via Ollama) or APIs to generate a natural language summary of *why* the candidate fits the role.
- **REST API**: Develop a FastAPI wrapper to allow easy integration with existing ATS platforms (Workday, Greenhouse).
- **Custom Weight Configuration**: Allow recruiters to adjust the scoring weights dynamically via the UI for different types of roles.
- **Resume Feedback**: Generate automated, constructive feedback for rejected candidates to improve candidate experience.
- **Candidate Clustering**: Group similar candidates together to help recruiters process archetypes of applicants.
- **A/B Testing**: Framework to test different scoring formulas against historical recruiter decisions.

## 9. Conclusion

The Resume Screening Agent effectively demonstrates how hybrid NLP techniques can solve the high-volume resume screening problem. By combining the precision of statistical text analysis with the deep contextual understanding of modern transformer models, the system provides a robust, interpretable, and objective ranking of candidates. 

This project successfully addresses the challenge criteria by delivering a fully functional, privacy-preserving, local AI tool that significantly reduces manual screening time while offering transparent, explainable scoring metrics.
