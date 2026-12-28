
import streamlit as st
import database

st.set_page_config(
    page_title="Resume Matching - HireTrack",
    page_icon="🤖",
    layout="wide"
)

database.create_tables()

st.title("🤖 Resume Matching System")
st.write("Compare candidate resumes with job requirements.")

st.divider()

candidates = database.get_candidates()
jobs = database.get_jobs()

if not candidates:
    st.warning("Please upload a candidate resume first.")
    st.stop()

candidate_options = {
    f"{c[1]} - Candidate ID: {c[0]}": c
    for c in candidates
}

selected_name = st.selectbox(
    "Select Candidate",
    list(candidate_options.keys())
)

candidate = candidate_options[selected_name]

candidate_id = candidate[0]
candidate_name = candidate[1]
job_id = candidate[5]
resume_text = candidate[7] or ""

job = next((j for j in jobs if j[0] == job_id), None)

if job is None:
    st.error("The job linked to this candidate was not found.")
    st.stop()

st.subheader("📋 Candidate Information")

col1, col2 = st.columns(2)

with col1:
    st.write("**Candidate:**", candidate_name)
    st.write("**Email:**", candidate[2])

with col2:
    st.write("**Job Applied For:**", job[1])
    st.write("**Department:**", job[2])

st.divider()

st.subheader("🔍 Job Requirements")
st.write("**Required Skills:**", job[3])

if not resume_text.strip():
    st.error("No resume text found. Please upload a text-based PDF or DOCX resume.")
    st.stop()

if st.button("🚀 Analyze Resume", type="primary"):

    required_skills = [
        skill.strip().lower()
        for skill in job[3].replace("\n", ",").split(",")
        if skill.strip()
    ]

    resume_lower = resume_text.lower()

    matched_skills = []
    missing_skills = []

    for skill in required_skills:
        if skill in resume_lower:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    if required_skills:
        score = round(
            (len(matched_skills) / len(required_skills)) * 100,
            2
        )
    else:
        score = 0

    if score >= 70:
        recommendation = "Shortlist"
    elif score >= 40:
        recommendation = "Further Review"
    else:
        recommendation = "Not a Match"

    details = (
        "Matched Skills: " + ", ".join(matched_skills)
        + "\nMissing Skills: " + ", ".join(missing_skills)
    )

    database.save_analysis(
        candidate_id,
        score,
        recommendation,
        details
    )

    st.session_state["analysis_result"] = {
        "score": score,
        "matched": matched_skills,
        "missing": missing_skills,
        "recommendation": recommendation
    }

if "analysis_result" in st.session_state:

    result = st.session_state["analysis_result"]

    st.divider()
    st.subheader("📊 Resume Analysis Results")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Resume Match Score", str(result["score"]) + "%")

    with col2:
        st.metric("Matching Skills", len(result["matched"]))

    st.progress(result["score"] / 100)

    st.subheader("✅ Matched Skills")

    if result["matched"]:
        for skill in result["matched"]:
            st.success(skill.title())
    else:
        st.info("No matching skills found.")

    st.subheader("❌ Missing Skills")

    if result["missing"]:
        for skill in result["missing"]:
            st.warning(skill.title())
    else:
        st.success("All required skills were found.")

    st.subheader("🎯 Recommendation")

    st.info(result["recommendation"])

    st.caption(
        "This score measures keyword matches only. "
        "It does not prove candidate ability or determine hiring suitability. "
        "HR should review the resume and conduct interviews before making a decision."
    )

def save_analysis(candidate_id, match_score, recommendation, details):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO analyses
        (candidate_id, match_score, recommendation, analysis_details)
        VALUES (?, ?, ?, ?)
        """,
        (candidate_id, match_score, recommendation, details)
    )

    cursor.execute(
        """
        UPDATE candidates
        SET status = ?
        WHERE candidate_id = ?
        """,
        (recommendation, candidate_id)
    )

    conn.commit()
    conn.close()
