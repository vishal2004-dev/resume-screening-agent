import csv
import json
import os
import logging
import io
from typing import List, Dict

logger = logging.getLogger(__name__)

def export_csv(ranked_candidates: List[Dict], filepath: str = 'output/rankings.csv') -> str:
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    
    fieldnames = ['Rank', 'Name', 'Email', 'Phone', 'Score', 'TF-IDF Score', 
                  'Semantic Score', 'Skill Match', 'Education Match', 
                  'Skills', 'Education', 'Experience', 'Recommendation', 'Reasoning']
                  
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for c in ranked_candidates:
            row = {
                'Rank': c.get('rank', ''),
                'Name': c.get('name', ''),
                'Email': c.get('email', ''),
                'Phone': c.get('phone', ''),
                'Score': c.get('final_score', ''),
                'TF-IDF Score': c.get('tfidf_score', ''),
                'Semantic Score': c.get('semantic_score', ''),
                'Skill Match': c.get('skill_match_score', ''),
                'Education Match': c.get('education_match_score', ''),
                'Skills': ', '.join(c.get('skills', [])) if isinstance(c.get('skills'), list) else c.get('skills', ''),
                'Education': ', '.join([e.get('degree', '') for e in c.get('education', [])]) if isinstance(c.get('education'), list) else c.get('education', ''),
                'Experience': c.get('experience_bracket') or c.get('experience', ''),
                'Recommendation': c.get('recommendation', ''),
                'Reasoning': c.get('reasoning', '')
            }
            writer.writerow(row)
            
    logger.info(f"Exported rankings to {filepath}")
    return filepath

def export_json(ranked_candidates: List[Dict], filepath: str = 'output/rankings.json') -> str:
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    
    from datetime import datetime
    data = {
        'screening_date': datetime.now().isoformat(),
        'total_candidates': len(ranked_candidates),
        'scoring_formula': '(0.50 * semantic + 0.25 * tfidf + 0.15 * skill_match + 0.10 * education_match) * 100',
        'candidates': ranked_candidates
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
        
    logger.info(f"Exported rankings to {filepath}")
    return filepath

def get_csv_download_data(ranked_candidates: List[Dict]) -> str:
    output = io.StringIO()
    fieldnames = ['Rank', 'Name', 'Email', 'Phone', 'Score', 'TF-IDF Score', 
                  'Semantic Score', 'Skill Match', 'Education Match', 
                  'Skills', 'Education', 'Experience', 'Recommendation', 'Reasoning']
                  
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    
    for c in ranked_candidates:
        row = {
            'Rank': c.get('rank', ''),
            'Name': c.get('name', ''),
            'Email': c.get('email', ''),
            'Phone': c.get('phone', ''),
            'Score': c.get('final_score', ''),
            'TF-IDF Score': c.get('tfidf_score', ''),
            'Semantic Score': c.get('semantic_score', ''),
            'Skill Match': c.get('skill_match_score', ''),
            'Education Match': c.get('education_match_score', ''),
            'Skills': ', '.join(c.get('skills', [])) if isinstance(c.get('skills'), list) else c.get('skills', ''),
            'Education': ', '.join([e.get('degree', '') for e in c.get('education', [])]) if isinstance(c.get('education'), list) else c.get('education', ''),
            'Experience': c.get('experience_bracket') or c.get('experience', ''),
            'Recommendation': c.get('recommendation', ''),
            'Reasoning': c.get('reasoning', '')
        }
        writer.writerow(row)
        
    return output.getvalue()

def get_json_download_data(ranked_candidates: List[Dict]) -> str:
    from datetime import datetime
    data = {
        'screening_date': datetime.now().isoformat(),
        'total_candidates': len(ranked_candidates),
        'scoring_formula': '(0.50 * semantic + 0.25 * tfidf + 0.15 * skill_match + 0.10 * education_match) * 100',
        'candidates': ranked_candidates
    }
    return json.dumps(data, indent=2)
