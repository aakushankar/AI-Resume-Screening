import os
from typing import List, Dict
import streamlit as st
import pandas as pd
from database import initialize_database, insert_resume, insert_result, fetch_all_results
from resume_parser import parse_resume
from similarity import load_model, score_resumes
from skills import compare_skills
from report import build_resume_report
from preprocess import extract_job_skills

UPLOAD_DIR = "uploaded_resumes"
REPORT_DIR = "reports"


def save_uploaded_file(uploaded_file) -> str:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    target_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(target_path, "wb") as out_file:
        out_file.write(uploaded_file.getbuffer())
    return target_path


def create_feedback(parsed: Dict[str, object], score: float, missing_skills: List[str]) -> str:
    feedback = []
    if score >= 85:
        feedback.append("Strong fit: the resume aligns very well with the job description.")
    elif score >= 65:
        feedback.append("Good fit: some skills and experience match, but there is room to improve.")
    else:
        feedback.append("Low fit: the resume needs stronger alignment with the job description.")

    if missing_skills:
        feedback.append(f"Key missing skills: {', '.join(missing_skills[:8])}.")
        feedback.append("Consider adding relevant projects, certifications, or experience that highlight these skills.")
    else:
        feedback.append("All extracted job skills appear in the resume.")

    if not parsed.get("email"):
        feedback.append("Add a professional email address in the contact section.")
    if not parsed.get("phone"):
        feedback.append("Add a contact phone number.")
    if not parsed.get("education"):
        feedback.append("Include your education history with degree, institution, and year.")
    if not parsed.get("experience"):
        feedback.append("Include detailed work experience or project history.")
    return " ".join(feedback)


def render_candidate_card(candidate: Dict[str, object]) -> None:
    st.markdown(f"### {candidate.get('name') or candidate.get('file_name')}")
    st.write(f"**Match Score:** {candidate.get('score', 0):.1f}%")
    st.progress(min(max(candidate.get('score', 0) / 100, 0), 1.0))
    st.write("**Email:**", candidate.get("email") or "N/A")
    st.write("**Phone:**", candidate.get("phone") or "N/A")
    st.write("**Matched Skills:**", ", ".join(candidate.get("matching_skills", [])) or "None")
    st.write("**Missing Skills:**", ", ".join(candidate.get("missing_skills", [])) or "None")
    st.write("**Feedback:**", candidate.get("feedback", "No feedback provided."))
    st.write("**Education:**", "; ".join(candidate.get("education", [])) or "N/A")
    st.write("**Experience:**", "; ".join(candidate.get("experience", [])) or "N/A")
    st.markdown("---")


def show_ranked_results(ranked_resumes: List[Dict[str, object]], job_description: str) -> None:
    st.subheader("Ranked Resume Matches")
    if not ranked_resumes:
        st.info("No resumes have been scored yet.")
        return

    chart_data = pd.DataFrame({
        "Candidate": [candidate.get("name") or candidate.get("file_name") for candidate in ranked_resumes],
        "Match Score": [candidate.get("score", 0) for candidate in ranked_resumes],
    }).set_index("Candidate")
    st.bar_chart(chart_data)

    st.markdown("### Candidate Summaries")
    for candidate in ranked_resumes:
        render_candidate_card(candidate)

    unique_missing = sorted({skill for candidate in ranked_resumes for skill in candidate.get("missing_skills", [])})
    if unique_missing:
        st.warning(f"Common missing skills across resumes: {', '.join(unique_missing[:15])}")

    os.makedirs(REPORT_DIR, exist_ok=True)
    report_file = os.path.join(REPORT_DIR, f"resume_screening_report_{len(ranked_resumes)}.pdf")
    build_resume_report(report_file, job_description, ranked_resumes)
    with open(report_file, "rb") as report_handle:
        st.download_button(
            label="Download PDF Report",
            data=report_handle,
            file_name=os.path.basename(report_file),
            mime="application/pdf",
        )


def main() -> None:
    st.set_page_config(page_title="AI Resume Screening", page_icon=":mag_right:", layout="wide")
    initialize_database()

    st.title("AI Resume Screening System")
    st.markdown("Upload multiple resumes, paste a job description, and get ranked candidate matches with skills analysis and generated feedback.")

    with st.sidebar:
        st.header("Job Matcher")
        job_description = st.text_area("Paste the job description here", height=240)
        job_skills = extract_job_skills(job_description)
        st.markdown("**Detected skills in JD:**")
        st.write(", ".join(job_skills) if job_skills else "No recognizable skills detected yet.")

    uploaded_files = st.file_uploader("Upload PDF, DOCX or TXT resumes", type=["pdf", "docx", "txt"], accept_multiple_files=True)

    if uploaded_files:
        if st.button("Screen Uploaded Resumes"):
            if not job_description.strip():
                st.error("Please enter the job description before screening resumes.")
            else:
                with st.spinner("Loading semantic similarity model..."):
                    model = load_model()

                parsed_candidates: List[Dict[str, object]] = []
                for uploaded_file in uploaded_files:
                    try:
                        saved_path = save_uploaded_file(uploaded_file)
                        parsed = parse_resume(saved_path)
                        parsed["file_path"] = saved_path
                        parsed["resume_id"] = insert_resume(parsed)
                        parsed_candidates.append(parsed)
                    except Exception as exc:
                        st.error(f"Failed to parse {uploaded_file.name}: {exc}")

                if parsed_candidates:
                    scores = score_resumes(job_description, [candidate["text"] for candidate in parsed_candidates], model=model)
                    ranked_results: List[Dict[str, object]] = []
                    for candidate, score in zip(parsed_candidates, scores):
                        skill_match = compare_skills(candidate.get("skills", []), job_skills)
                        feedback = create_feedback(candidate, score, skill_match["missing_skills"])
                        result = {
                            **candidate,
                            "score": score,
                            "matching_skills": skill_match["matching_skills"],
                            "missing_skills": skill_match["missing_skills"],
                            "feedback": feedback,
                        }
                        insert_result(
                            candidate["resume_id"],
                            job_description,
                            score,
                            result["matching_skills"],
                            result["missing_skills"],
                            feedback,
                        )
                        ranked_results.append(result)

                    ranked_results = sorted(ranked_results, key=lambda item: item["score"], reverse=True)
                    show_ranked_results(ranked_results, job_description)

    st.sidebar.markdown("---")
    st.sidebar.header("Stored Results")
    if st.sidebar.button("Show stored screening results"):
        stored = fetch_all_results()
        if stored:
            st.sidebar.write(stored)
        else:
            st.sidebar.info("No stored results yet.")


if __name__ == "__main__":
    main()
