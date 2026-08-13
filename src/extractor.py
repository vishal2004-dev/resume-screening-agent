import re
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# Try to import from src.utils, fallback to defaults if not found
try:
    from src.utils import SKILLS_DICTIONARY, EDUCATION_LEVELS, EXPERIENCE_BRACKETS
except ImportError:
    SKILLS_DICTIONARY = ['Python', 'Java', 'C++', 'JavaScript', 'HTML', 'CSS', 'Machine Learning', 'Data Science', 'SQL', 'AWS', 'Docker', 'Kubernetes']
    EDUCATION_LEVELS = {'B.Tech': 1, 'M.Tech': 2, 'BSc': 1, 'MSc': 2, 'Ph.D': 3, 'Bachelor': 1, 'Master': 2, 'PhD': 3}
    EXPERIENCE_BRACKETS = [(0, 2, 'Entry'), (2, 5, 'Mid'), (5, 10, 'Senior'), (10, 100, 'Expert')]

def extract_name(text: str) -> str:
    """
    Extracts the name from the resume text.
    Takes the first non-empty, non-email, non-phone line.
    Skips common header lines.
    """
    if not text:
        return 'Unknown'
        
    skip_keywords = ['resume', 'curriculum vitae', 'cv', 'profile', 'summary']
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if line is a common header
        if line.lower() in skip_keywords:
            continue
            
        # Check if line looks like an email or phone
        if extract_email(line) != 'Not Found' or extract_phone(line) != 'Not Found':
            continue
            
        # Clean up the line (remove special chars except spaces/hyphens)
        clean_name = re.sub(r'[^a-zA-Z\s\-]', '', line).strip()
        
        # Heuristic: name shouldn't be too long, typical names are short
        if 0 < len(clean_name) <= 50 and len(clean_name.split()) <= 4:
            return clean_name.title()
            
    return 'Unknown'

def extract_email(text: str) -> str:
    """
    Extracts the first email address found in the text.
    """
    if not text:
        return 'Not Found'
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else 'Not Found'

def extract_phone(text: str) -> str:
    """
    Extracts the first phone number found in the text.
    Supports Indian, International, and General formats.
    """
    if not text:
        return 'Not Found'
    
    # Matches formats like +91-12345-67890, 911234567890, +1-123-456-7890, 1234567890
    pattern = r'(?:\+?91[-.\s]?)?\d{5}[-.\s]?\d{5}|(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    match = re.search(pattern, text)
    return match.group(0) if match else 'Not Found'

def extract_skills(text: str) -> List[str]:
    """
    Extracts skills from the text based on SKILLS_DICTIONARY.
    """
    if not text:
        return []
    
    found_skills = set()
    text_lower = text.lower()
    
    for skill in SKILLS_DICTIONARY:
        skill_lower = skill.lower()
        if len(skill_lower) <= 3:
            # Word boundary matching for short skills to avoid false positives (e.g., 'R', 'Go', 'C')
            if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                found_skills.add(skill)
        else:
            # Substring matching for multi-word skills (e.g., 'machine learning')
            if skill_lower in text_lower:
                found_skills.add(skill)
                
    return sorted(list(found_skills))

def extract_education(text: str) -> List[Dict]:
    """
    Extracts education details based on EDUCATION_LEVELS and common fields of study.
    """
    if not text:
        return []
        
    education = []
    text_lower = text.lower()
    
    fields_of_study = ['computer science', 'information technology', 'electronics', 'mathematics', 'statistics', 'data science', 'engineering']
    
    # Iterate through lines to map degrees to nearby fields
    lines = text_lower.split('\n')
    
    for level, level_info in EDUCATION_LEVELS.items():
        # Handle both dict format {'full_name': ..., 'weight': 0.8} and plain float
        if isinstance(level_info, dict):
            weight = level_info.get('weight', 0.5)
        else:
            weight = float(level_info) if level_info else 0.5
            
        if level.lower() in text_lower:
            found_field = 'Unknown'
            # Check for fields of study near the degree mention
            for line in lines:
                if level.lower() in line:
                    for field in fields_of_study:
                        if field in line or field in text_lower:
                            found_field = field.title()
                            break
                    break
            education.append({'degree': level, 'field': found_field, 'weight': weight})
            
    return education

def extract_experience_years(text: str) -> float:
    """
    Extracts the total years of experience from the text.
    Uses regex to find explicit statements or date ranges.
    """
    if not text:
        return 0.0
        
    text_lower = text.lower()
    
    # 1. Look for explicit mentions like '5 years of experience', '3+ yrs'
    explicit_pattern = r'(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)(?:\s*of\s*experience)?'
    match = re.search(explicit_pattern, text_lower)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            pass
            
    # 2. Look for date ranges if explicit years not found
    # E.g., Jan 2020 - Present, 2018-2022
    years = re.findall(r'\b(19\d{2}|20\d{2})\b', text)
    if len(years) >= 2:
        try:
            years = sorted([int(y) for y in years])
            return float(years[-1] - years[0])
        except ValueError:
            pass
            
    return 0.0

def get_experience_bracket(years: float) -> str:
    """
    Maps years of experience to a bracket label using EXPERIENCE_BRACKETS.
    """
    for item in EXPERIENCE_BRACKETS:
        if isinstance(item, dict):
            if item.get('min', 0) <= years <= item.get('max', 100):
                return item.get('label', 'Unknown')
        elif isinstance(item, (tuple, list)) and len(item) == 3:
            min_y, max_y, label = item
            if min_y <= years <= max_y:
                return label
    return '0-1 years'

def extract_certifications(text: str) -> List[str]:
    """
    Extracts known certifications from the text based on keywords and patterns.
    """
    if not text:
        return []
        
    known_certs = ['AWS Certified', 'Azure Certified', 'Google Cloud', 'PMP', 'Scrum Master', 'CISSP', 'CFA']
    found_certs = set()
    text_lower = text.lower()
    
    for cert in known_certs:
        if cert.lower() in text_lower:
            found_certs.add(cert)
            
    # Look for generic certification mentions
    cert_pattern = r'\b(certified|certification|certificate)\b'
    if re.search(cert_pattern, text_lower) and not found_certs:
        # A simple fallback, could be improved by looking at words surrounding the match
        pass
            
    return list(found_certs)

def extract_all(text: str) -> Dict:
    """
    Orchestrates all extraction functions and returns a comprehensive dictionary.
    """
    logger.info("Starting information extraction...")
    try:
        years = extract_experience_years(text)
        result = {
            'name': extract_name(text),
            'email': extract_email(text),
            'phone': extract_phone(text),
            'skills': extract_skills(text),
            'education': extract_education(text),
            'experience_years': years,
            'experience_bracket': get_experience_bracket(years),
            'certifications': extract_certifications(text),
        }
        logger.info("Information extraction successful.")
        return result
    except Exception as e:
        logger.error(f"Error during extraction: {e}")
        return {
            'name': 'Unknown',
            'email': 'Not Found',
            'phone': 'Not Found',
            'skills': [],
            'education': [],
            'experience_years': 0.0,
            'experience_bracket': 'Unknown',
            'certifications': [],
        }
