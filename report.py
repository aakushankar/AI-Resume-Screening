from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from datetime import datetime
from typing import Dict, List


def build_resume_report(report_path: str, job_description: str, ranked_results: List[Dict[str, object]]) -> str:
    doc = SimpleDocTemplate(report_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Resume Screening Report", styles["Title"]))
    story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}", styles["Normal"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Job Description", styles["Heading2"]))
    story.append(Paragraph(job_description, styles["BodyText"]))
    story.append(Spacer(1, 12))

    table_data = [["Rank", "Candidate", "Score", "Matched Skills", "Missing Skills"]]
    for index, result in enumerate(ranked_results, start=1):
        table_data.append([
            str(index),
            result.get("name") or result.get("file_name", "Unknown"),
            f"{result.get('score', 0):.1f}%",
            ", ".join(result.get("matching_skills", [])),
            ", ".join(result.get("missing_skills", [])),
        ])

    table = Table(table_data, colWidths=[40, 130, 70, 160, 160])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#36454F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (2, 1), (2, -1), "CENTER"),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 18))

    for result in ranked_results:
        story.append(Paragraph(f"Candidate: {result.get('name') or result.get('file_name', 'Unknown')}", styles["Heading3"]))
        story.append(Paragraph(f"Score: {result.get('score', 0):.1f}%", styles["BodyText"]))
        story.append(Paragraph("Feedback:", styles["Heading4"]))
        story.append(Paragraph(result.get("feedback", "No feedback generated."), styles["BodyText"]))
        story.append(Spacer(1, 12))

    doc.build(story)
    return report_path
