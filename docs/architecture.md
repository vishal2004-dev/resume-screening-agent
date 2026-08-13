# System Architecture

## Overview

The Resume Screening Agent is designed as a modular, local-first Python application. It leverages lightweight Natural Language Processing (NLP) models to ensure absolute data privacy while delivering state-of-the-art semantic matching capabilities. The system is built around a central pipeline that orchestrates parsing, extracting, embedding, scoring, and storing candidate data.

## Module Descriptions

1. **Parser Module (`parser.py`)**
   - Responsible for reading raw files (PDF, DOCX, TXT).
   - Normalizes text by removing excessive whitespace and standardizing casing.
   
2. **Extractor Module (`extractor.py`)**
   - Uses regex and heuristic-based logic.
   - Extracts PII (Names, Emails, Phone numbers).
   - Identifies skills based on a predefined dictionary utilizing word boundaries to prevent false positives.
   - Extracts education levels based on degree keywords.

3. **NLP Engine (`nlp_engine.py`)**
   - Manages the heavy lifting for text comparison.
   - **TF-IDF Component**: Uses `scikit-learn` for statistical keyword matching.
   - **Semantic Component**: Uses `sentence-transformers` (`all-MiniLM-L6-v2`) to generate deep semantic embeddings.

4. **Scoring Engine (`scorer.py`)**
   - Aggregates data from the Extractor and NLP Engine.
   - Applies the weighted formula to calculate individual component scores and the final aggregate score.

5. **Storage / Database (`database.py`)**
   - Handles all interactions with the SQLite database.
   - Manages table creation, candidate insertion, and retrieval of ranked lists.

6. **User Interface (`app.py`)**
   - Built with Streamlit for a responsive, interactive web application.
   - Handles file uploads, triggers the pipeline, and displays results in tabular and graphical formats.

## Data Flow Diagram

```mermaid
graph TD
    subgraph Input
        JD[Job Description File]
        Resumes[Candidate Resumes]
    end

    subgraph Processing Pipeline
        Parser[Text Parser]
        Extractor[Entity Extractor]
        NlpEngine[NLP Engine]
        Scorer[Scoring Engine]
        
        JD --> Parser
        Resumes --> Parser
        
        Parser --> Extractor
        Parser --> NlpEngine
        
        Extractor --> Scorer
        NlpEngine --> Scorer
    end

    subgraph Storage & Output
        DB[(SQLite DB)]
        UI[Streamlit Dashboard]
        CSV[Export Files]
        
        Scorer --> DB
        DB --> UI
        DB --> CSV
    end
```

## Screening Process Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant App as Streamlit UI
    participant DB as Database
    participant Core as Pipeline Core
    participant NLP as NLP Engine

    User->>App: Upload Job Description
    App->>Core: Parse & Initialize JD
    Core->>NLP: Generate JD Embeddings
    NLP-->>Core: JD Vectors
    
    User->>App: Upload Resumes (PDF/DOCX)
    App->>Core: Process Batch
    
    loop For each Resume
        Core->>Core: Parse Text
        Core->>Core: Extract Skills/Education
        Core->>NLP: Calculate Semantic & TF-IDF Sim
        NLP-->>Core: Similarity Scores
        Core->>Core: Compute Final Score
        Core->>DB: Save Candidate Record
    end
    
    App->>DB: Fetch Ranked Candidates
    DB-->>App: Results Dataset
    App-->>User: Display Leaderboard & Charts
```

## Database Schema Diagram

```mermaid
erDiagram
    CANDIDATES {
        string id PK "UUID"
        string filename "Original file name"
        string name "Extracted name"
        string email "Extracted email"
        string phone "Extracted phone"
        text raw_text "Parsed resume text"
        string skills "JSON list of skills"
        string education "Highest education level"
        float semantic_score "0-100"
        float tfidf_score "0-100"
        float skill_score "0-100"
        float edu_score "0-100"
        float final_score "Aggregate score 0-100"
        datetime created_at "Timestamp"
    }
```

## Technology Justification

| Technology | Purpose | Justification |
|------------|---------|---------------|
| **Python 3.9+** | Core Language | Industry standard for NLP, Data Science, and rapid prototyping. |
| **Streamlit** | Web Interface | Allows building interactive data apps in pure Python without needing front-end expertise (React/HTML/JS). |
| **Sentence Transformers** | Semantic Matching | Provides state-of-the-art dense vector embeddings while being small enough (`all-MiniLM-L6-v2` is ~80MB) to run efficiently on CPU. |
| **Scikit-Learn** | TF-IDF Processing | Reliable, fast, and standard library for traditional NLP and vectorization tasks. |
| **PyPDF2 / python-docx** | Document Parsing | Standard, lightweight libraries with minimal dependencies for reading common resume formats. |
| **SQLite3** | Data Storage | Built into Python, requires zero configuration, stores data in a single file, perfect for local desktop tools. |
| **Pandas** | Data Manipulation | Essential for managing structured data before displaying it in the UI or exporting to CSV. |

## Scalability Considerations

While the current architecture is designed as a local, single-user tool, the modular design allows for clear scalability paths:

1. **Processing Scaling**: The processing loop in `app.py` currently runs sequentially. This can easily be updated to use Python's `multiprocessing` or `concurrent.futures` to process multiple resumes in parallel, significantly speeding up large batches.
2. **Database Migration**: The SQLite database logic is abstracted. Moving to a production-scale system would simply require updating the connection strings and utilizing an ORM (like SQLAlchemy) to connect to PostgreSQL.
3. **Model Offloading**: For enterprise scale, the local Sentence Transformers could be swapped with API calls to dedicated embedding microservices (e.g., hosted on AWS SageMaker or via OpenAI endpoints) without altering the core Scoring Engine logic.
