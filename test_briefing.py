
import unittest
from briefing import generate_briefing, format_briefing


class TestCandidateBriefing(unittest.TestCase):

    def setUp(self):
        self.candidate = {
            "name": "Test Candidate",
            "skills": ["Python", "Machine Learning", "Generative AI"],
            "projects": [
                {
                    "name": "AI Resume Analyzer",
                    "description": "An application that evaluates resumes against job descriptions.",
                    "technologies": ["Python", "LLM API", "Streamlit"],
                    "contribution": "Developed resume analysis and skill matching."
                }
            ]
        }

    def test_briefing_generation(self):
        result = generate_briefing(self.candidate)
        self.assertIsNotNone(result)

    def test_briefing_formatting(self):
        result = generate_briefing(self.candidate)
        formatted = format_briefing(result)
        self.assertIsInstance(formatted, str)
        self.assertTrue(len(formatted) > 0)


if __name__ == "__main__":
    unittest.main()
