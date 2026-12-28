# 💼 HireTrack – AI-Powered HR Recruitment Management System

HireTrack is a web-based HR recruitment management system developed using Python and Streamlit. It helps HR professionals manage job requirements, analyse candidate resumes, compare skills and monitor recruitment activities through an interactive dashboard.

## 🚀 Features

- **Job Requirements Management:** Create and manage job openings with required skills, education and experience.
- **Resume Upload:** Upload candidate resumes in PDF and DOCX formats.
- **Resume Analysis:** Extract text and store candidate information.
- **Resume Matching:** Compare resumes with job requirements using keyword matching and TF-IDF similarity.
- **Candidate Management:** View candidate details, search candidates and update recruitment status.
- **Recruitment Analytics:** Visualise candidate statistics, application trends and match scores.
- **PDF Reports:** Generate and download individual candidate recruitment reports.
- **Interactive Dashboard:** View recruitment statistics and access all major modules.

## 🛠️ Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Plotly
- Scikit-learn
- PDFPlumber
- Python-docx
- ReportLab

## 📂 Project Structure

```text
HireTrack/
│
├── app.py
├── database.py
├── requirements.txt
├── .gitignore
├── pages/
│   ├── 1_Job_Requirements.py
│   ├── 2_Resume_Analysis.py
│   ├── 3_Resume_Matching.py
│   ├── 4_Candidate_Management.py
│   ├── 5_Recruitment_Analytics.py
│   └── 6_Candidate_Report.py
│
├── uploads/
└── hiretrack.db
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd HireTrack
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python -m streamlit run app.py
```

### 5. Open the application

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## 🎯 How It Works

1. HR enters job requirements manually.
2. Candidate resumes are uploaded.
3. The application extracts resume text.
4. Resume skills and job requirements are compared.
5. A match score and screening recommendation are generated.
6. HR manages candidate statuses and reviews recruitment analytics.
7. Individual candidate reports can be downloaded as PDF files.

## 📊 Resume Matching Method

HireTrack uses:
- Keyword-based skill matching.
- TF-IDF vectorization.
- Cosine similarity.

The final match score combines skill matching and text similarity.

**Note:** Match scores are screening indicators, not proof of candidate ability. Final hiring decisions must always involve human evaluation.

## 🔮 Future Enhancements

- Cloud database integration.
- Advanced semantic resume matching.
- Email notifications for recruitment updates.
- Secure HR authentication and role-based access.
- Improved candidate reporting and analytics.

## 👩‍💻 Developer

**Developed as a Computer Science Engineering project.**

## 📄 License

This project is intended for educational and demonstration purposes.
