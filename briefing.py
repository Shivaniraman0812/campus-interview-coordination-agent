
import json


def generate_briefing(candidate):
    """
    Generate a structured interviewer briefing
    from candidate resume information.
    """

    name = candidate.get("name", "Not provided")
    role = candidate.get("role", "Not specified")
    skills = candidate.get("skills", [])
    projects = candidate.get("projects", [])
    experience = candidate.get("experience", "Not provided")

    briefing = {
        "candidate_name": name,
        "target_role": role,
        "experience": experience,
        "technical_skills": skills,
        "project_highlights": [],
        "suggested_questions": []
    }

    for project in projects:
        briefing["project_highlights"].append({
            "project_name": project.get("name", "Unnamed project"),
            "description": project.get("description", ""),
            "technologies": project.get("technologies", []),
            "key_contribution": project.get("contribution", "")
        })

    # Generate relevant interview questions
    for skill in skills[:3]:
        briefing["suggested_questions"].append(
            f"Can you explain your practical experience with {skill}?"
        )

    for project in projects[:2]:
        briefing["suggested_questions"].append(
            f"Can you explain the architecture and challenges of your project: {project.get('name', 'your project')}?"
        )

    return briefing


def format_briefing(briefing):
    """Format the briefing as a readable one-page document."""

    lines = [
        "INTERVIEWER BRIEFING PACK",
        "=" * 40,
        f"Candidate: {briefing['candidate_name']}",
        f"Target Role: {briefing['target_role']}",
        f"Experience: {briefing['experience']}",
        "",
        "TECHNICAL SKILLS",
        "-" * 40
    ]

    lines.extend(
        f"- {skill}" for skill in briefing["technical_skills"]
    )

    lines.extend(["", "PROJECT HIGHLIGHTS", "-" * 40])

    for project in briefing["project_highlights"]:
        lines.extend([
            f"Project: {project['project_name']}",
            f"Description: {project['description']}",
            f"Technologies: {', '.join(project['technologies'])}",
            f"Contribution: {project['key_contribution']}",
            ""
        ])

    lines.extend(["SUGGESTED INTERVIEW QUESTIONS", "-" * 40])

    lines.extend(
        f"- {question}"
        for question in briefing["suggested_questions"]
    )

    return "\n".join(lines)
