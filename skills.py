import re
from typing import List

STANDARD_SKILLS = [
    "python", "java", "c++", "javascript", "react", "angular", "node.js", "django", "flask", "sql",
    "nosql", "mongodb", "postgresql", "aws", "azure", "google cloud", "gcp", "docker", "kubernetes",
    "machine learning", "deep learning", "nlp", "computer vision", "data analysis", "data visualization",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "power bi", "tableau", "excel",
    "project management", "agile", "scrum", "jira", "communication", "leadership", "seo", "content strategy",
    "salesforce", "crm", "html", "css", "rest api", "graphql", "spark", "hadoop", "linux",
    "git", "github", "bitbucket", "azure devops", "security", "networking", "technical support"
]

SKILL_PATTERN = re.compile(r"\b(" + r"|".join(re.escape(skill) for skill in STANDARD_SKILLS) + r")\b", re.I)


def extract_skills(text: str) -> List[str]:
    found = set()
    for match in SKILL_PATTERN.finditer(text):
        found.add(match.group(0).strip().lower())
    return sorted(found)


def compare_skills(candidate_skills: List[str], job_skills: List[str]) -> dict:
    candidate_set = {skill.lower() for skill in candidate_skills}
    job_set = {skill.lower() for skill in job_skills}
    matching = sorted(candidate_set & job_set)
    missing = sorted(job_set - candidate_set)
    return {
        "matching_skills": matching,
        "missing_skills": missing,
        "skill_coverage": (len(matching) / len(job_set) * 100) if job_set else 0,
    }
