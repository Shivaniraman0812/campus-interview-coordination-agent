
from briefing import generate_briefing, format_briefing

candidate = {
    "name": "Shivani Raman",
    "role": "AI Engineer",
    "experience": "Final-year B.E. CSE student",
    "skills": [
        "Python",
        "Machine Learning",
        "Generative AI",
        "RAG"
    ],
    "projects": [
        {
            "name": "AI Resume Analyzer",
            "description": "An application that evaluates resumes against job descriptions.",
            "technologies": ["Python", "LLM API", "Streamlit"],
            "contribution": "Developed resume analysis and skill matching."
        },
        {
            "name": "Document Question Answering",
            "description": "A system that answers questions from uploaded documents.",
            "technologies": ["Python", "RAG", "Vector Database"],
            "contribution": "Implemented document retrieval and answer generation."
        }
    ]
}

briefing = generate_briefing(candidate)

print(format_briefing(briefing))
