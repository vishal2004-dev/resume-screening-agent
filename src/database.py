import sqlite3
import json
import logging
import os
from datetime import datetime
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

DB_PATH = 'database/screening.db'

def init_db(db_path: str = DB_PATH) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    email TEXT,
                    phone TEXT,
                    resume_file TEXT,
                    skills TEXT,
                    education TEXT,
                    experience TEXT,
                    tfidf_score REAL,
                    semantic_score REAL,
                    skill_match_score REAL,
                    education_match_score REAL,
                    final_score REAL,
                    rank INTEGER,
                    recommendation TEXT,
                    reasoning TEXT,
                    screened_date TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS screening_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_description TEXT,
                    total_candidates INTEGER,
                    session_date TEXT
                )
            ''')
            conn.commit()
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")

def insert_candidate(candidate: Dict, db_path: str = DB_PATH) -> int:
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO candidates (
                    name, email, phone, resume_file, skills, education, experience,
                    tfidf_score, semantic_score, skill_match_score, education_match_score,
                    final_score, rank, recommendation, reasoning, screened_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                candidate.get('name'),
                candidate.get('email'),
                candidate.get('phone'),
                candidate.get('filename') or candidate.get('resume_file') or candidate.get('filepath'),
                json.dumps(candidate.get('skills', [])),
                json.dumps(candidate.get('education', [])),
                candidate.get('experience_bracket') or candidate.get('experience', ''),
                candidate.get('tfidf_score'),
                candidate.get('semantic_score'),
                candidate.get('skill_match_score'),
                candidate.get('education_match_score'),
                candidate.get('final_score'),
                candidate.get('rank'),
                candidate.get('recommendation'),
                candidate.get('reasoning'),
                datetime.now().isoformat()
            ))
            conn.commit()
            return cursor.lastrowid
    except sqlite3.Error as e:
        logger.error(f"Error inserting candidate: {e}")
        return -1

def insert_session(jd_text: str, total_candidates: int, db_path: str = DB_PATH) -> int:
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO screening_sessions (job_description, total_candidates, session_date)
                VALUES (?, ?, ?)
            ''', (jd_text, total_candidates, datetime.now().isoformat()))
            conn.commit()
            return cursor.lastrowid
    except sqlite3.Error as e:
        logger.error(f"Error inserting session: {e}")
        return -1

def get_all_candidates(db_path: str = DB_PATH) -> List[Dict]:
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM candidates ORDER BY rank')
            rows = cursor.fetchall()
            
            candidates = []
            for row in rows:
                c = dict(row)
                if c.get('skills'):
                    c['skills'] = json.loads(c['skills'])
                if c.get('education'):
                    c['education'] = json.loads(c['education'])
                candidates.append(c)
            return candidates
    except sqlite3.Error as e:
        logger.error(f"Error retrieving candidates: {e}")
        return []

def get_candidate_by_name(name: str, db_path: str = DB_PATH) -> List[Dict]:
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM candidates WHERE name LIKE ?', (f'%{name}%',))
            rows = cursor.fetchall()
            
            candidates = []
            for row in rows:
                c = dict(row)
                if c.get('skills'):
                    c['skills'] = json.loads(c['skills'])
                if c.get('education'):
                    c['education'] = json.loads(c['education'])
                candidates.append(c)
            return candidates
    except sqlite3.Error as e:
        logger.error(f"Error retrieving candidate by name: {e}")
        return []

def clear_database(db_path: str = DB_PATH) -> None:
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM candidates')
            cursor.execute('DELETE FROM screening_sessions')
            conn.commit()
            logger.info("Database cleared.")
    except sqlite3.Error as e:
        logger.error(f"Error clearing database: {e}")

def get_screening_history(db_path: str = DB_PATH) -> List[Dict]:
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM screening_sessions ORDER BY session_date DESC')
            return [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as e:
        logger.error(f"Error retrieving screening history: {e}")
        return []
