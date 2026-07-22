import sqlite3
import json
from datetime import datetime
from typing import Dict, Any, List

DB_PATH = "resumes.db"

CREATE_RESUMES_TABLE = """
CREATE TABLE IF NOT EXISTS resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT,
    file_path TEXT,
    extracted_text TEXT,
    name TEXT,
    email TEXT,
    phone TEXT,
    education TEXT,
    experience TEXT,
    skills TEXT,
    uploaded_at TEXT
)
"""

CREATE_RESULTS_TABLE = """
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resume_id INTEGER,
    job_description TEXT,
    score REAL,
    matching_skills TEXT,
    missing_skills TEXT,
    feedback TEXT,
    created_at TEXT,
    FOREIGN KEY(resume_id) REFERENCES resumes(id)
)
"""


def get_connection(path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database(path: str = DB_PATH) -> None:
    conn = get_connection(path)
    with conn:
        conn.execute(CREATE_RESUMES_TABLE)
        conn.execute(CREATE_RESULTS_TABLE)
    conn.close()


def insert_resume(parsed_resume: Dict[str, Any], path: str = DB_PATH) -> int:
    conn = get_connection(path)
    with conn:
        cursor = conn.execute(
            "INSERT INTO resumes (file_name, file_path, extracted_text, name, email, phone, education, experience, skills, uploaded_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                parsed_resume.get("file_name"),
                parsed_resume.get("file_path", ""),
                parsed_resume.get("text"),
                parsed_resume.get("name"),
                parsed_resume.get("email"),
                parsed_resume.get("phone"),
                json.dumps(parsed_resume.get("education", [])),
                json.dumps(parsed_resume.get("experience", [])),
                json.dumps(parsed_resume.get("skills", [])),
                datetime.utcnow().isoformat(),
            ),
        )
    conn.close()
    return cursor.lastrowid


def insert_result(resume_id: int, job_description: str, score: float, matching_skills: List[str], missing_skills: List[str], feedback: str, path: str = DB_PATH) -> int:
    conn = get_connection(path)
    with conn:
        cursor = conn.execute(
            "INSERT INTO results (resume_id, job_description, score, matching_skills, missing_skills, feedback, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                resume_id,
                job_description,
                score,
                json.dumps(matching_skills),
                json.dumps(missing_skills),
                feedback,
                datetime.utcnow().isoformat(),
            ),
        )
    conn.close()
    return cursor.lastrowid


def fetch_all_results(path: str = DB_PATH) -> List[Dict[str, Any]]:
    conn = get_connection(path)
    with conn:
        rows = conn.execute(
            "SELECT r.id, u.file_name, u.name, u.email, u.phone, u.skills, r.score, r.matching_skills, r.missing_skills, r.feedback, r.created_at FROM results r JOIN resumes u ON r.resume_id = u.id ORDER BY r.score DESC"
        ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def fetch_resume_by_id(resume_id: int, path: str = DB_PATH) -> Dict[str, Any]:
    conn = get_connection(path)
    with conn:
        row = conn.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,)).fetchone()
    conn.close()
    return dict(row) if row else {}


def deserialize_json_field(row: sqlite3.Row, key: str):
    value = row.get(key)
    try:
        return json.loads(value) if value else []
    except json.JSONDecodeError:
        return []
