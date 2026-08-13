import unittest
import os
import sys

# Ensure src is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils import clean_text, get_recommendation, SKILLS_DICTIONARY, EDUCATION_LEVELS
from src.parser import parse_txt, parse_resume
from src.extractor import extract_skills, extract_email, extract_phone, extract_experience_years, extract_all
from src.scorer import compute_tfidf_score, compute_skill_match, compute_education_match, compute_final_score
from src.ranker import rank_candidates, get_ranking_summary

class TestResumeScreeningAgent(unittest.TestCase):

    def test_clean_text(self):
        text = "Hello World! This is a TEST."
        cleaned = clean_text(text)
        self.assertEqual(cleaned, "hello world this is a test")

    def test_extract_email(self):
        text = "Contact me at john.doe@example.com for opportunities."
        email = extract_email(text)
        self.assertEqual(email, "john.doe@example.com")

    def test_extract_phone(self):
        text = "Phone: +91-98765-43210"
        phone = extract_phone(text)
        self.assertTrue("98765" in phone)

    def test_extract_skills(self):
        text = "Experienced in Python, SQL, Machine Learning, and AWS."
        skills = extract_skills(text)
        self.assertIn("python", skills)
        self.assertIn("sql", skills)
        self.assertIn("machine learning", skills)
        self.assertIn("aws", skills)

    def test_experience_years(self):
        text = "I have 5 years of experience in software development."
        years = extract_experience_years(text)
        self.assertEqual(years, 5.0)

    def test_tfidf_score(self):
        jd = "Senior Python Developer with SQL experience"
        resume = "Python developer skilled in SQL and Django"
        score = compute_tfidf_score(jd, resume)
        self.assertGreater(score, 0.0)

    def test_skill_match(self):
        jd_skills = ['python', 'sql', 'aws']
        candidate_skills = ['python', 'sql', 'docker']
        match = compute_skill_match(jd_skills, candidate_skills)
        self.assertAlmostEqual(match, 2/3)

    def test_final_score_formula(self):
        # Formula: (0.50 * sem + 0.25 * tfidf + 0.15 * skill + 0.10 * edu) * 100
        score = compute_final_score(0.8, 0.6, 0.5, 1.0)
        expected = (0.50 * 0.8 + 0.25 * 0.6 + 0.15 * 0.5 + 0.10 * 1.0) * 100
        self.assertAlmostEqual(score, round(expected, 2))

    def test_rank_candidates(self):
        candidates = [
            {'name': 'Bob', 'final_score': 50.0},
            {'name': 'Alice', 'final_score': 80.0},
            {'name': 'Charlie', 'final_score': 30.0}
        ]
        ranked = rank_candidates(candidates)
        self.assertEqual(ranked[0]['name'], 'Alice')
        self.assertEqual(ranked[0]['rank'], 1)
        self.assertEqual(ranked[2]['name'], 'Charlie')

    def test_ranking_summary(self):
        candidates = [
            {'name': 'Alice', 'final_score': 80.0, 'recommendation': 'Strongly Recommended'},
            {'name': 'Bob', 'final_score': 65.0, 'recommendation': 'Recommended'}
        ]
        summary = get_ranking_summary(candidates)
        self.assertEqual(summary['total_candidates'], 2)
        self.assertEqual(summary['shortlisted_count'], 2)

if __name__ == '__main__':
    unittest.main()
