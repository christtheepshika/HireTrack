
import streamlit as st
import sqlite3
import pandas as pd
from io import BytesIO
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

st.set_page_config(
    page_title="Candidate Report - HireTrack",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Candidate PDF Report")
st.write("Generate and download individual candidate recruitment reports.")
st.divider()

conn = sqlite3.connect("hiretrack.db")

candidates = pd.read_sql_query(
    "SELECT * FROM candidates", conn
)

analyses = pd.read_sql_query(
    "SELECT * FROM analyses ORDER BY analysis_id DESC", conn
)

jobs = pd.read_sql_query(
    "SELECT * FROM jobs", conn
)

conn.close()

if candidates.empty:
    st.warning("No candidates available. Upload a resume first.")
    st.stop()

candidate_options = {
    f"{row['candidate_name']} (ID: {row['candidate_id']})":
    row["candidate_id"]
    for _, row in candidates.iterrows()
}

selected_candidate = st.selectbox(
    "Select Candidate",
    list(candidate_options.keys())
)

candidate_id = candidate_options[selected_candidate]

candidate = candidates[
    candidates["candidate_id"] == candidate_id
].iloc[0]

candidate_analysis = analyses[
    analyses["candidate_id"] == candidate_id
]

job = jobs[jobs["job_id"] == candidate["job_id"]]

st.subheader("Candidate Information")

col1, col2 = st.columns(2)

with col1:
    st.write("**Name:**", candidate["candidate_name"])
    st.write("**Email:**", candidate["email"])
    st.write("**Phone:**", candidate["phone"])

with col2:
    st.write("**Status:**", candidate["status"])

    if not job.empty:
        st.write("**Applied Job:**", job.iloc[0]["job_title"])
    else:
        st.write("**Applied Job:** Not available")

if not candidate_analysis.empty:
    latest = candidate_analysis.iloc[0]

    st.divider()
    st.subheader("Resume Matching Results")

    col1, col2 = st.columns(2)

    col1.metric(
        "Match Score",
        f"{latest['match_score']:.1f}%"
    )

    col2.metric(
        "Recommendation",
        latest["recommendation"]
    )

    st.write("**Analysis Details:**")
    st.write(latest["analysis_details"])

else:
    st.info("This candidate has not completed resume matching yet.")

st.divider()

if st.button("Generate PDF Report", width="stretch"):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph("HireTrack - Candidate Recruitment Report", styles["Title"])
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Candidate Information", styles["Heading2"])
    )

    candidate_data = [
        ["Field", "Details"],
        ["Candidate ID", str(candidate["candidate_id"])],
        ["Candidate Name", str(candidate["candidate_name"])],
        ["Email", str(candidate["email"])],
        ["Phone", str(candidate["phone"])],
        ["Status", str(candidate["status"])]
    ]

    if not job.empty:
        candidate_data.append(
            ["Applied Job", str(job.iloc[0]["job_title"])]
        )

    table = Table(candidate_data, colWidths=[140, 340])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B73")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(table)
    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Resume Matching Results", styles["Heading2"])
    )

    if not candidate_analysis.empty:

        latest = candidate_analysis.iloc[0]

        result_data = [
            ["Field", "Details"],
            ["Match Score", f"{latest['match_score']:.1f}%"],
            ["Recommendation", str(latest["recommendation"])]
        ]

        result_table = Table(result_data, colWidths=[140, 340])

        result_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B73")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ]))

        story.append(result_table)
        story.append(Spacer(1, 15))

        story.append(
            Paragraph("Analysis Details", styles["Heading3"])
        )

        details = str(latest["analysis_details"]).replace("\n", "<br/>")

        story.append(
            Paragraph(details, styles["BodyText"])
        )

    else:
        story.append(
            Paragraph(
                "Resume matching has not been completed for this candidate.",
                styles["BodyText"]
            )
        )

    story.append(Spacer(1, 30))

    story.append(
        Paragraph(
            "Note: Match scores are screening indicators only. "
            "The final hiring decision must be made by HR.",
            styles["Italic"]
        )
    )

    document.build(story)

    pdf_data = buffer.getvalue()
    buffer.close()

    filename = (
        str(candidate["candidate_name"]).replace(" ", "_")
        + "_Report.pdf"
    )

    st.success("Candidate report generated successfully!")

    st.download_button(
        label="⬇️ Download Candidate Report",
        data=pdf_data,
        file_name=filename,
        mime="application/pdf",
        width="stretch"
    )
