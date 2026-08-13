import logging
import functools
import numpy as np
from typing import Dict, List, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.utils import get_recommendation
import time

logger = logging.getLogger(__name__)

@functools.lru_cache(maxsize=1)
def load_semantic_model(model_name='all-MiniLM-L6-v2'):
    try:
        from sentence_transformers import SentenceTransformer
        start_time = time.time()
        logger.info(f"Loading semantic model {model_name}...")
        model = SentenceTransformer(model_name)
        logger.info(f"Model loaded in {time.time() - start_time:.2f} seconds.")
        return model
    except ImportError:
        logger.warning("sentence-transformers is not installed. Semantic model unavailable.")
        return None
    except Exception as e:
        logger.error(f"Error loading model {model_name}: {e}")
        return None

def compute_tfidf_score(jd_text: str, resume_text: str) -> float:
    if not jd_text or not resume_text:
        return 0.0
    try:
        vectorizer = TfidfVectorizer(stop_words='english', max_features=5000, ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([jd_text, resume_text])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return float(similarity)
    except Exception as e:
        logger.error(f"Error computing TF-IDF score: {e}")
        return 0.0

def compute_semantic_score(jd_text: str, resume_text: str, model=None) -> float:
    if not jd_text or not resume_text:
        return 0.0
    if model is None:
        model = load_semantic_model()
    if model is None:
        logger.warning("Semantic model unavailable. Falling back to TF-IDF score.")
        return compute_tfidf_score(jd_text, resume_text)
    
    try:
        jd_embedding = model.encode([jd_text])
        resume_embedding = model.encode([resume_text])
        similarity = cosine_similarity(jd_embedding, resume_embedding)[0][0]
        return float(similarity)
    except Exception as e:
        logger.error(f"Error computing semantic score: {e}")
        return compute_tfidf_score(jd_text, resume_text)

def compute_skill_match(jd_skills: List[str], resume_skills: List[str]) -> float:
    if not jd_skills:
        return 0.0
    jd_skills_lower = set([s.lower() for s in jd_skills])
    resume_skills_lower = set([s.lower() for s in resume_skills])
    intersection = jd_skills_lower.intersection(resume_skills_lower)
    return float(len(intersection) / len(jd_skills_lower))

def compute_education_match(jd_text: str, candidate_education: List[Dict]) -> float:
    if not candidate_education:
        return 0.0
    
    max_weight = 0.0
    relevant_fields = ['computer science', 'information technology', 'data science', 
                       'electronics', 'mathematics', 'statistics', 'software engineering']
    
    for edu in candidate_education:
        weight = edu.get('weight', 0.0)
        degree = str(edu.get('degree', '')).lower()
        field = str(edu.get('field', '')).lower()
        
        # Boost if field matches tech JD relevant fields
        if any(rf in field or rf in degree for rf in relevant_fields):
            weight = min(1.0, weight + 0.2)
            
        if weight > max_weight:
            max_weight = weight
            
    return float(max_weight)

def compute_final_score(semantic: float, tfidf: float, skill_match: float, education_match: float) -> float:
    score = (0.50 * semantic + 0.25 * tfidf + 0.15 * skill_match + 0.10 * education_match) * 100
    score = max(0.0, min(100.0, score))
    return round(score, 2)

def generate_reasoning(candidate_info: Dict, jd_skills: List[str], scores: Dict) -> str:
    resume_skills = candidate_info.get('skills', [])
    jd_skills_lower = {s.lower() for s in jd_skills}
    resume_skills_lower = {s.lower() for s in resume_skills}
    
    matched = list(jd_skills_lower.intersection(resume_skills_lower))
    missing = list(jd_skills_lower - resume_skills_lower)
    
    experience = candidate_info.get('experience_bracket') or candidate_info.get('experience', 'Unknown')
    edu_list = candidate_info.get('education', [])
    top_edu = edu_list[0].get('degree', 'Unknown degree') if edu_list else 'Unknown degree'
    if edu_list and edu_list[0].get('field'):
        top_edu += f" in {edu_list[0].get('field')}"
        
    reasoning_parts = []
    
    strengths = []
    if matched:
        strengths.append(f"{', '.join(matched[:5])}")
    if top_edu != 'Unknown degree':
        strengths.append(f"relevant {top_edu}")
        
    if strengths:
        reasoning_parts.append(f"Strong match due to {', '.join(strengths)} ({experience} experience).")
        
    if missing:
        reasoning_parts.append(f"Missing skills: {', '.join(missing[:5])}.")
        
    recommendation = get_recommendation(scores.get('final_score', 0))
    reasoning_parts.append(f"{recommendation}.")
    
    return " ".join(reasoning_parts)

def score_candidate(jd_text: str, jd_skills: List[str], resume_text: str, candidate_info: Dict, model=None) -> Dict:
    tfidf_score = compute_tfidf_score(jd_text, resume_text)
    semantic_score = compute_semantic_score(jd_text, resume_text, model)
    skill_match_score = compute_skill_match(jd_skills, candidate_info.get('skills', []))
    education_match_score = compute_education_match(jd_text, candidate_info.get('education', []))
    
    final_score = compute_final_score(semantic_score, tfidf_score, skill_match_score, education_match_score)
    
    scores = {
        'tfidf_score': tfidf_score,
        'semantic_score': semantic_score,
        'skill_match_score': skill_match_score,
        'education_match_score': education_match_score,
        'final_score': final_score
    }
    
    reasoning = generate_reasoning(candidate_info, jd_skills, scores)
    recommendation = get_recommendation(final_score)
    
    resume_skills = candidate_info.get('skills', [])
    jd_skills_lower = {s.lower() for s in jd_skills}
    resume_skills_lower = {s.lower() for s in resume_skills}
    
    return {
        'tfidf_score': tfidf_score,
        'semantic_score': semantic_score,
        'skill_match_score': skill_match_score,
        'education_match_score': education_match_score,
        'final_score': final_score,
        'reasoning': reasoning,
        'recommendation': recommendation,
        'matched_skills': list(jd_skills_lower.intersection(resume_skills_lower)),
        'missing_skills': list(jd_skills_lower - resume_skills_lower),
    }
