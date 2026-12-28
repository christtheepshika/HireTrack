
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Recruitment Analytics - HireTrack",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Recruitment Analytics")
st.write("Analyze recruitment performance and candidate statistics.")

st.divider()

# Connect to database
conn = sqlite3.connect("hiretrack.db")

candidates = pd.read_sql_query(
    "SELECT * FROM candidates",
    conn
)

analyses = pd.read_sql_query(
    "SELECT * FROM analyses",
    conn
)

jobs = pd.read_sql_query(
    "SELECT * FROM jobs",
    conn
)

conn.close()

# Check candidate records
if candidates.empty:
    st.warning("No candidates found. Upload resumes to view analytics.")
    st.stop()

# Get latest match score for each candidate
if not analyses.empty:

    latest_scores = analyses.sort_values(
        "analysis_id"
    ).drop_duplicates(
        subset="candidate_id",
        keep="last"
    )

    candidates = candidates.merge(
        latest_scores[["candidate_id", "match_score"]],
        on="candidate_id",
        how="left"
    )

else:
    candidates["match_score"] = None

# Calculate statistics
total_candidates = len(candidates)

shortlisted = candidates["status"].isin(
    ["Shortlist", "Shortlisted"]
).sum()

rejected = candidates["status"].isin(
    ["Rejected", "Not a Match"]
).sum()

pending = candidates["status"].isin(
    ["Pending", "Further Review", "Interview Scheduled"]
).sum()

average_score = candidates["match_score"].mean()

# Recruitment overview
st.subheader("📌 Recruitment Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Candidates",
    total_candidates
)

col2.metric(
    "Shortlisted",
    int(shortlisted)
)

col3.metric(
    "Rejected",
    int(rejected)
)

if pd.notna(average_score):
    col4.metric(
        "Average Match Score",
        f"{average_score:.1f}%"
    )
else:
    col4.metric(
        "Average Match Score",
        "N/A"
    )

st.divider()

# Candidate status chart
st.subheader("📍 Candidate Status Distribution")

status_counts = candidates["status"].fillna(
    "Unknown"
).value_counts()

status_df = status_counts.reset_index()

status_df.columns = [
    "Status",
    "Candidates"
]

fig1 = px.pie(
    status_df,
    names="Status",
    values="Candidates",
    hole=0.45,
    title="Candidates by Recruitment Status"
)

st.plotly_chart(
    fig1,
    width="stretch"
)

st.divider()

# Job-wise applications
st.subheader("💼 Job-wise Applications")

if not jobs.empty:

    job_data = candidates.merge(
        jobs[["job_id", "job_title"]],
        on="job_id",
        how="left"
    )

    job_counts = job_data.groupby(
        "job_title"
    ).size().reset_index(
        name="Applications"
    )

    fig2 = px.bar(
        job_counts,
        x="job_title",
        y="Applications",
        text="Applications",
        title="Applications for Each Job",
        labels={
            "job_title": "Job Title",
            "Applications": "Number of Candidates"
        }
    )

    st.plotly_chart(
        fig2,
        width="stretch"
    )

else:
    st.info("No job openings available.")

st.divider()

# Resume match score distribution
st.subheader("🎯 Resume Match Score Distribution")

score_data = candidates.dropna(
    subset=["match_score"]
)

if not score_data.empty:

    fig3 = px.histogram(
        score_data,
        x="match_score",
        nbins=10,
        title="Candidate Match Scores",
        labels={
            "match_score": "Match Score (%)",
            "count": "Number of Candidates"
        }
    )

    st.plotly_chart(
        fig3,
        width="stretch"
    )

else:
    st.info("No resume matching results available yet.")

st.divider()

# Candidate records
st.subheader("📋 Recruitment Records")

display_columns = [
    "candidate_id",
    "candidate_name",
    "email",
    "status",
    "match_score"
]

display_data = candidates[display_columns].rename(
    columns={
        "candidate_id": "Candidate ID",
        "candidate_name": "Candidate Name",
        "email": "Email",
        "status": "Status",
        "match_score": "Match Score (%)"
    }
)

st.dataframe(
    display_data,
    width="stretch",
    hide_index=True
)

st.divider()

st.caption(
    "HireTrack Recruitment Analytics | "
    "Match scores are screening indicators and should not replace HR evaluation."
)
