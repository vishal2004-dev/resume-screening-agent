from typing import List, Dict

def rank_candidates(candidates: List[Dict]) -> List[Dict]:
    sorted_candidates = sorted(candidates, key=lambda x: x.get('final_score', 0), reverse=True)
    for i, candidate in enumerate(sorted_candidates, 1):
        candidate['rank'] = i
    return sorted_candidates

def get_top_n(ranked_candidates: List[Dict], n: int = 5) -> List[Dict]:
    return ranked_candidates[:n]

def get_shortlist(ranked_candidates: List[Dict]) -> List[Dict]:
    return [c for c in ranked_candidates if c.get('recommendation') in ['Strongly Recommended', 'Recommended']]

def get_ranking_summary(ranked_candidates: List[Dict]) -> Dict:
    if not ranked_candidates:
        return {
            'total_candidates': 0,
            'avg_score': 0.0,
            'average_score': 0.0,
            'max_score': 0.0,
            'top_score': 0.0,
            'min_score': 0.0,
            'shortlisted_count': 0,
            'strongly_recommended_count': 0,
            'recommended_count': 0,
            'maybe_count': 0,
            'not_recommended_count': 0
        }
        
    scores = [c.get('final_score', 0) for c in ranked_candidates]
    recommendations = [c.get('recommendation', '') for c in ranked_candidates]
    shortlisted = [c for c in ranked_candidates if c.get('recommendation') in ['Strongly Recommended', 'Recommended']]
    
    avg = sum(scores) / len(scores) if scores else 0.0
    mx = max(scores) if scores else 0.0
    mn = min(scores) if scores else 0.0
    
    return {
        'total_candidates': len(ranked_candidates),
        'avg_score': avg,
        'average_score': avg,
        'max_score': mx,
        'top_score': mx,
        'min_score': mn,
        'shortlisted_count': len(shortlisted),
        'strongly_recommended_count': recommendations.count('Strongly Recommended'),
        'recommended_count': recommendations.count('Recommended'),
        'maybe_count': recommendations.count('Maybe'),
        'not_recommended_count': recommendations.count('Not Recommended')
    }
