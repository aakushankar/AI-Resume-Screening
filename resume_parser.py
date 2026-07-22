import re
import json
from typing import List, Dict
from pdf_reader import extract_text
from preprocess import normalize_text
from skills import extract_skills, STANDARD_SKILLS

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_PATTERN = re.compile(r"(?:(?:\+?\d{1,3})?[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4})")
DEGREE_KEYWORDS = [
    "bachelor", "master", "mba", "phd", "doctorate", "associate", "diploma", "high school", "bs", "ba", "ms", "m.s.", "b.s.", "b.a.", "m.a.", "m.b.a.", "ph.d."
]
EDUCATION_HEADINGS = ["education", "academic", "qualifications", "education & training"]
EXPERIENCE_HEADINGS = ["experience", "work experience", "employment", "professional experience", "career history"]
SKILL_HEADINGS = ["skills", "technical skills", "expertise", "areas of strength"]


def extract_email(text: str) -> str:
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    match = PHONE_PATTERN.search(text)
    return match.group(0) if match else ""


def extract_name(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:8]:
        if EMAIL_PATTERN.search(line) or PHONE_PATTERN.search(line):
            continue
        tokens = line.split()
        if 2 <= len(tokens) <= 4 and all(token[0].isupper() for token in tokens if token):
            return line
    if lines:
        return lines[0]
    return ""


def extract_section(text: str, headings: List[str]) -> str:
    lowered = text.lower()
    for heading in headings:
        if heading in lowered:
            start = lowered.index(heading)
            snippet = text[start:]
            lines = snippet.splitlines()
            section_lines = []
            for line in lines[1:12]:
                if line.strip().lower() in [h.lower() for h in headings + EXPERIENCE_HEADINGS + SKILL_HEADINGS + EDUCATION_HEADINGS]:
                    break
                section_lines.append(line)
            return "\n".join(section_lines).strip()
    return ""


def extract_education(text: str) -> List[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    education = []
    for i, line in enumerate(lines):
        lower = line.lower()
        if any(keyword in lower for keyword in DEGREE_KEYWORDS):
            education.append(line)
        elif any(heading in lower for heading in EDUCATION_HEADINGS):
            for next_line in lines[i + 1:i + 8]:
                if next_line and next_line.lower() not in [h.lower() for h in EXPERIENCE_HEADINGS + SKILL_HEADINGS + EDUCATION_HEADINGS]:
                    education.append(next_line)
    return education


def extract_experience(text: str) -> List[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    experience = []
    for i, line in enumerate(lines):
        lower = line.lower()
        if any(heading in lower for heading in EXPERIENCE_HEADINGS):
            for next_line in lines[i + 1:i + 14]:
                if next_line and next_line.lower() not in [h.lower() for h in EXPERIENCE_HEADINGS + SKILL_HEADINGS + EDUCATION_HEADINGS]:
                    experience.append(next_line)
    if not experience:
        for line in lines:
            if re.search(r"\b(\d{4}|present|current|years|month|month[s]?)\b", line, re.I):
                experience.append(line)
    return experience


def parse_resume(file_path: str) -> Dict[str, object]:
    try:
        text = extract_text(file_path)
        if not text:
            raise ValueError("Unable to extract text from resume.")

        normalized = normalize_text(text)
        parsed = {
            "file_name": file_path.split("\\")[-1],
            "text": normalized,
            "name": extract_name(normalized),
            "email": extract_email(normalized),
            "phone": extract_phone(normalized),
            "education": extract_education(normalized),
            "experience": extract_experience(normalized),
            "skills": extract_skills(normalized),
        }
        return parsed
    except Exception as exc:
        raise RuntimeError(f"Resume parsing failed for {file_path}: {exc}") from exc


def summarize_parsed(parsed: Dict[str, object]) -> str:
    return json.dumps(parsed, indent=2)
