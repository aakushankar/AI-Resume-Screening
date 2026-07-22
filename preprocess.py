import re
from typing import List
from skills import extract_skills


def normalize_text(text: str) -> str:
    """Collapse whitespace and keep cleaned resume content."""
    if not text:
        return ""
    cleaned = re.sub(r"\r\n|\r", "\n", text)
    cleaned = re.sub(r"\n{2,}", "\n\n", cleaned)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    return cleaned.strip()


def extract_job_skills(text: str) -> List[str]:
    """Extract recognized skills from a job description."""
    return extract_skills(text)
