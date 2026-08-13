import os
import re
import logging
from datetime import datetime
from typing import Dict, Any, List

# 1. SKILLS_DICTIONARY
SKILLS_DICTIONARY = {
    # Programming
    'python', 'java', 'c++', 'c#', 'javascript', 'typescript', 'r', 'go', 'rust', 'scala', 'ruby', 'php', 'swift', 'kotlin', 'matlab', 'perl', 'shell', 'bash',
    # Data & ML
    'machine learning', 'deep learning', 'nlp', 'computer vision', 'data science', 'data analysis', 'data engineering', 'statistical modeling', 'feature engineering', 'model deployment',
    # Frameworks
    'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy', 'spark', 'hadoop', 'flask', 'django', 'fastapi', 'spring boot', 'react', 'angular', 'node.js',
    # Cloud & DevOps
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'ci/cd', 'jenkins', 'terraform', 'ansible', 'mlops',
    # Databases
    'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra', 'elasticsearch', 'neo4j',
    # Tools
    'git', 'linux', 'power bi', 'tableau', 'excel', 'jira', 'confluence',
    # Certifications
    'aws certified', 'azure certified', 'google cloud certified', 'pmp', 'scrum master'
}

# 2. EDUCATION_LEVELS
EDUCATION_LEVELS: Dict[str, Dict[str, Any]] = {
    'phd': {'full_name': 'Doctor of Philosophy', 'weight': 1.0},
    'ph.d': {'full_name': 'Doctor of Philosophy', 'weight': 1.0},
    'doctorate': {'full_name': 'Doctorate', 'weight': 1.0},
    'm.tech': {'full_name': 'Master of Technology', 'weight': 0.9},
    'mtech': {'full_name': 'Master of Technology', 'weight': 0.9},
    'm.e': {'full_name': 'Master of Engineering', 'weight': 0.9},
    'me': {'full_name': 'Master of Engineering', 'weight': 0.9},
    'msc': {'full_name': 'Master of Science', 'weight': 0.85},
    'm.sc': {'full_name': 'Master of Science', 'weight': 0.85},
    'ms': {'full_name': 'Master of Science', 'weight': 0.85},
    'mba': {'full_name': 'Master of Business Administration', 'weight': 0.85},
    'mca': {'full_name': 'Master of Computer Applications', 'weight': 0.85},
    'b.tech': {'full_name': 'Bachelor of Technology', 'weight': 0.8},
    'btech': {'full_name': 'Bachelor of Technology', 'weight': 0.8},
    'b.e': {'full_name': 'Bachelor of Engineering', 'weight': 0.8},
    'be': {'full_name': 'Bachelor of Engineering', 'weight': 0.8},
    'bsc': {'full_name': 'Bachelor of Science', 'weight': 0.7},
    'b.sc': {'full_name': 'Bachelor of Science', 'weight': 0.7},
    'bca': {'full_name': 'Bachelor of Computer Applications', 'weight': 0.7},
    'b.com': {'full_name': 'Bachelor of Commerce', 'weight': 0.5},
    'ba': {'full_name': 'Bachelor of Arts', 'weight': 0.5},
}

# 3. EXPERIENCE_BRACKETS
EXPERIENCE_BRACKETS: List[Dict[str, Any]] = [
    {'label': '0-1 years', 'min': 0, 'max': 1},
    {'label': '1-3 years', 'min': 1, 'max': 3},
    {'label': '3-5 years', 'min': 3, 'max': 5},
    {'label': '5+ years', 'min': 5, 'max': 100},
]

# 4. RECOMMENDATION_THRESHOLDS
def get_recommendation(score: float) -> str:
    """
    Get recommendation based on score.
    
    Args:
        score: The calculated score (0-100).
        
    Returns:
        Recommendation category string.
    """
    if score >= 75:
        return 'Strongly Recommended'
    elif score >= 60:
        return 'Recommended'
    elif score >= 45:
        return 'Maybe'
    else:
        return 'Not Recommended'

# 5. clean_text
def clean_text(text: str) -> str:
    """
    Normalize whitespace, lowercase, and strip special characters.
    
    Args:
        text: Input string to clean.
        
    Returns:
        Cleaned lowercase string.
    """
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# 6. setup_logging
def setup_logging(log_dir: str = 'logs', verbose: bool = False) -> logging.Logger:
    """
    Set up Python logging with file and console handlers.
    
    Args:
        log_dir: Directory to store log files.
        verbose: Set log level to DEBUG if True.
        
    Returns:
        Configured logger instance.
    """
    ensure_directory(log_dir)
    
    logger = logging.getLogger('screening')
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    
    # Avoid duplicate handlers if setup is called multiple times
    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # File handler
        file_handler = logging.FileHandler(os.path.join(log_dir, 'screening.log'))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
    return logger

# 7. get_timestamp
def get_timestamp() -> str:
    """
    Get current timestamp in ISO format.
    
    Returns:
        ISO formatted timestamp string.
    """
    return datetime.now().isoformat()

# 8. ensure_directory
def ensure_directory(path: str) -> None:
    """
    Create directory if it doesn't exist.
    
    Args:
        path: Path to directory.
    """
    if not os.path.exists(path):
        os.makedirs(path)
