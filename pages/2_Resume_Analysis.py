
import streamlit as st
import database
import pdfplumber
from docx import Document
from io import BytesIO
import os
import uuid

st.set_page_config(
    page_title="Resume Analysis - HireTrack",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Resume Upload")
st.write("Upload candidate resumes and connect them with job openings.")

st.divider()

jobs = database.get_jobs()

if not jobs:
    st.warning("No job openings found. Please add a job first.")
    st.stop()

st.subheader("👤 Candidate Details")

with st.form("resume_form"):

    name = st.text_input("Candidate Name")
    email = st.text_input("Email Address")
    phone = st.text_input("Phone Number")

    job_options = {
        f"{job[1]} - {job[2]} (ID: {job[0]})": job[0]
        for job in jobs
    }

    selected_job = st.selectbox(
        "Select Job Opening",
        list(job_options.keys())
    )

    uploaded_file = st.file_uploader(
        "Upload Resume",
        type=["pdf", "docx"]
    )

    submitted = st.form_submit_button("Upload Resume")

    if submitted:

        if not name.strip():
            st.error("Please enter the candidate name.")

        elif not email.strip():
            st.error("Please enter the email address.")

        elif not uploaded_file:
            st.error("Please upload a resume.")

        else:
            os.makedirs("uploads", exist_ok=True)

            extension = uploaded_file.name.split(".")[-1].lower()
            file_name = str(uuid.uuid4()) + "." + extension
            file_path = os.path.join("uploads", file_name)

            file_bytes = uploaded_file.getvalue()

            with open(file_path, "wb") as file:
                file.write(file_bytes)

            resume_text = ""

            if extension == "pdf":
                with pdfplumber.open(BytesIO(file_bytes)) as pdf:
                    for page in pdf.pages:
                        resume_text += page.extract_text() or ""

            elif extension == "docx":
                document = Document(BytesIO(file_bytes))
                for paragraph in document.paragraphs:
                    resume_text += paragraph.text + "\n"

            job_id = job_options[selected_job]

            database.add_candidate(
                name,
                email,
                phone,
                file_path,
                job_id,
                resume_text
            )

            st.success("Resume uploaded successfully!")
            st.write("**Candidate:**", name)
            st.write("**Selected Job:**", selected_job)
            st.write("**Extracted Text Length:**", len(resume_text), "characters")

            if resume_text.strip():
                with st.expander("View Extracted Resume Text"):
                    st.text(resume_text)
            else:
                st.warning(
                    "No text was extracted. This may be a scanned PDF. "
                    "Text extraction will need OCR support."
                )

st.divider()

st.subheader("📋 Uploaded Candidates")

candidates = database.get_candidates()

if candidates:
    for candidate in candidates:
        with st.expander(f"👤 {candidate[1]}"):
            st.write("**Email:**", candidate[2])
            st.write("**Phone:**", candidate[3])
            st.write("**Resume File:**", candidate[4])
            st.write("**Job ID:**", candidate[5])
            st.write("**Status:**", candidate[6])
else:
    st.info("No candidates uploaded yet.")

def save_analysis(candidate_id, match_score, recommendation, details):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO analyses
        (candidate_id, match_score, recommendation, analysis_details)
        VALUES (?, ?, ?, ?)
    """, (candidate_id, match_score, recommendation, details))

    cursor.execute("""
        UPDATE candidates
        SET status = ?
        WHERE candidate_id = ?
    """, (recommendation, candidate_id))

    conn.commit()
    conn.close()
