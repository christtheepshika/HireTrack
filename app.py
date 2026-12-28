
import streamlit as st
import database
import sqlite3
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="HireTrack | HR Recruitment",
    page_icon="💼",
    layout="wide"
)
database.create_tables()
st.markdown("""
<style>
.stApp {
    background-color: #F3F6FC;
}
.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #203864;
}
.subtitle {
    font-size: 17px;
    color: #52647A;
}
.metric-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border-left: 5px solid #4169E1;
    box-shadow: 0 3px 12px rgba(0,0,0,0.07);
}
.metric-label {
    color: #52647A;
    font-size: 15px;
}
.metric-value {
    color: #203864;
    font-size: 30px;
    font-weight: bold;
}
.section-title {
    color: #203864;
    font-size: 23px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-title">💼 HireTrack</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI-Powered HR Recruitment Management System</div>',
    unsafe_allow_html=True
)

st.divider()

st.markdown("""
### Welcome to HireTrack! 👋

Manage job requirements, upload candidate resumes, analyse skills,
compare candidates and monitor recruitment performance from one place.
""")

conn = sqlite3.connect("hiretrack.db")

jobs = pd.read_sql_query("SELECT * FROM jobs", conn)
candidates = pd.read_sql_query("SELECT * FROM candidates", conn)
analyses = pd.read_sql_query(
    "SELECT * FROM analyses ORDER BY analysis_id DESC", conn
)

conn.close()

total_jobs = len(jobs)
total_candidates = len(candidates)

shortlisted = candidates["status"].isin(
    ["Shortlist", "Shortlisted"]
).sum() if not candidates.empty else 0

pending = candidates["status"].isin(
    ["Pending", "Further Review", "Interview Scheduled"]
).sum() if not candidates.empty else 0

st.markdown(
    '<div class="section-title">📊 Recruitment Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

metrics = [
    (col1, "Total Jobs", total_jobs, "#4169E1"),
    (col2, "Total Candidates", total_candidates, "#8A4FFF"),
    (col3, "Shortlisted", int(shortlisted), "#159D75"),
    (col4, "Pending Review", int(pending), "#E69A20")
]

for column, label, value, color in metrics:
    with column:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color:{color}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

st.divider()

st.markdown(
    '<div class="section-title">🚀 Recruitment Modules</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.info("### 📋 Job Requirements")
    st.write("Create and manage job openings and required skills.")
    st.page_link("pages/1_Job_Requirements.py", label="Open Job Requirements")

with col2:
    st.success("### 📄 Resume Analysis")
    st.write("Upload candidate resumes and save candidate information.")
    st.page_link("pages/2_Resume_Analysis.py", label="Open Resume Analysis")

with col3:
    st.warning("### 🎯 Resume Matching")
    st.write("Compare candidate resumes with job requirements.")
    st.page_link("pages/3_Resume_Matching.py", label="Open Resume Matching")

col1, col2 = st.columns(2)

with col1:
    st.info("### 👥 Candidate Management")
    st.write("Search candidates and update their recruitment status.")
    st.page_link("pages/4_Candidate_Management.py", label="Manage Candidates")

with col2:
    st.success("### 📊 Recruitment Analytics")
    st.write("View recruitment statistics and charts.")
    st.page_link("pages/5_Recruitment_Analytics.py", label="View Analytics")
col1, col2, col3 = st.columns(3)

with col1:
    st.info("### 📑 Candidate Reports")
    st.write("Generate and download candidate recruitment reports.")
    st.page_link(
        "pages/6_Candidate_Report.py",
        label="Generate PDF Report"
    )
st.divider()

st.markdown(
    '<div class="section-title">📈 Candidate Status Overview</div>',
    unsafe_allow_html=True
)

if not candidates.empty:
    status_data = candidates["status"].fillna("Unknown").value_counts()
    chart_data = status_data.reset_index()
    chart_data.columns = ["Status", "Candidates"]

    fig = px.pie(
        chart_data,
        names="Status",
        values="Candidates",
        hole=0.5,
        title="Candidate Recruitment Status"
    )

    st.plotly_chart(fig, width="stretch")
else:
    st.info("No candidates available. Upload resumes to see the chart.")

st.divider()

st.markdown(
    '<div class="section-title">🕒 Recent Candidates</div>',
    unsafe_allow_html=True
)

if not candidates.empty:
    recent = candidates.sort_values(
        "candidate_id", ascending=False
    ).head(5)

    st.dataframe(
        recent[["candidate_id", "candidate_name", "email", "status"]]
        .rename(columns={
            "candidate_id": "Candidate ID",
            "candidate_name": "Candidate Name",
            "email": "Email",
            "status": "Status"
        }),
        width="stretch",
        hide_index=True
    )
else:
    st.info("No candidate records available yet.")

st.divider()

st.caption(
    "HireTrack | HR Recruitment Management System | "
    "Match scores support screening and do not replace HR decisions."
)
