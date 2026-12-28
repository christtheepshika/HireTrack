import os

import streamlit as st
import database
import sqlite3

st.set_page_config(
    page_title="Candidate Management - HireTrack",
    page_icon="👥",
    layout="wide"
)

database.create_tables()

st.title("👥 Candidate Management")
st.write("View and manage all candidate applications.")

st.divider()

candidates = database.get_candidates()

conn = sqlite3.connect("hiretrack.db")
cursor = conn.cursor()

if not candidates:
    st.info("No candidates available. Please upload resumes first.")
    conn.close()
    st.stop()

cursor.execute("""
    SELECT candidate_id, MAX(match_score)
    FROM analyses
    GROUP BY candidate_id
""")

scores = dict(cursor.fetchall())
conn.close()

total = len(candidates)
shortlisted = sum(1 for c in candidates if c[6] == "Shortlist")
review = sum(1 for c in candidates if c[6] == "Further Review")
rejected = sum(1 for c in candidates if c[6] in ["Not a Match", "Rejected"])

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Candidates", total)
col2.metric("Shortlisted", shortlisted)
col3.metric("Further Review", review)
col4.metric("Rejected", rejected)

st.divider()

st.subheader("📋 Candidate Records")

search = st.text_input("🔍 Search Candidate by Name")

for candidate in candidates:

    candidate_id = candidate[0]
    name = candidate[1]
    email = candidate[2]
    phone = candidate[3]
    resume_path = candidate[4]
    job_id = candidate[5]
    status = candidate[6]

    if search.lower() not in name.lower():
        continue

    score = scores.get(candidate_id, "Not Analyzed")

    with st.expander(f"👤 {name} | Match Score: {score}%"):

        st.write("**Candidate ID:**", candidate_id)
        st.write("**Email:**", email)
        st.write("**Phone:**", phone)
        st.write("**Job ID:**", job_id)
        st.write("**Match Score:**", score)
        st.write("**Current Status:**", status)

        if os.path.exists(resume_path):
            with open(resume_path, "rb") as file:
                st.download_button(
                    "📥 Download Resume",
                    data=file.read(),
                    file_name=os.path.basename(resume_path)
                )

        new_status = st.selectbox(
            "Update Candidate Status",
            [
                "Pending",
                "Shortlist",
                "Further Review",
                "Interview Scheduled",
                "Rejected"
            ],
            index=[
                "Pending",
                "Shortlist",
                "Further Review",
                "Interview Scheduled",
                "Rejected"
            ].index(status) if status in [
                "Pending",
                "Shortlist",
                "Further Review",
                "Interview Scheduled",
                "Rejected"
            ] else 0,
            key=f"status_{candidate_id}"
        )

        if st.button("Update Status", key=f"update_{candidate_id}"):

            conn = sqlite3.connect("hiretrack.db")
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE candidates
                SET status = ?
                WHERE candidate_id = ?
            """, (new_status, candidate_id))

            conn.commit()
            conn.close()

            st.success("Candidate status updated!")
            st.rerun()
