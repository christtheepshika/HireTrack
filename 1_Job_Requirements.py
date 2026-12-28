
import streamlit as st
import database

st.set_page_config(
    page_title="Job Requirements - HireTrack",
    page_icon="💼",
    layout="wide"
)

st.title("💼 Job Requirements")
st.write("Add and manage job openings for your recruitment process.")

st.divider()

st.subheader("➕ Add a New Job")

with st.form("job_form"):

    job_title = st.text_input("Job Title", placeholder="Example: Python Developer")

    department = st.selectbox(
        "Department",
        ["IT", "HR", "Finance", "Marketing", "Data Science", "Other"]
    )

    education = st.selectbox(
        "Required Education",
        ["Any Degree", "B.E/B.Tech", "B.Sc", "BCA", "MCA", "M.E/M.Tech", "MBA", "Other"]
    )

    experience = st.number_input(
        "Required Experience (Years)",
        min_value=0,
        max_value=40,
        value=0
    )

    required_skills = st.text_area(
        "Required Skills",
        placeholder="Example: Python, SQL, Java, Communication"
    )

    additional_requirements = st.text_area(
        "Additional Requirements",
        placeholder="Enter any other job requirements..."
    )

    submitted = st.form_submit_button("Save Job")

    if submitted:
        if job_title.strip() == "":
            st.error("Please enter a job title.")

        elif required_skills.strip() == "":
            st.error("Please enter the required skills.")

        else:
            database.add_job(
                job_title,
                department,
                required_skills,
                education,
                experience,
                additional_requirements
            )

            st.success("Job added successfully!")
            st.rerun()

st.divider()

st.subheader("📋 Available Job Openings")

jobs = database.get_jobs()

if jobs:
    for job in jobs:
        with st.expander(f"💼 {job[1]} - {job[2]}"):
            st.write("**Job ID:**", job[0])
            st.write("**Department:**", job[2])
            st.write("**Required Skills:**", job[3])
            st.write("**Education:**", job[4])
            st.write("**Experience:**", job[5], "years")
            st.write("**Additional Requirements:**", job[6])
else:
    st.info("No job openings added yet. Add your first job above.")
