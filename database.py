
import sqlite3

def get_connection():
    return sqlite3.connect("hiretrack.db")


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_title TEXT,
            department TEXT,
            required_skills TEXT,
            education TEXT,
            experience INTEGER,
            additional_requirements TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            candidate_id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT,
            email TEXT,
            phone TEXT,
            resume_path TEXT,
            job_id INTEGER,
            status TEXT DEFAULT 'Pending',
            resume_text TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            match_score REAL,
            recommendation TEXT,
            analysis_details TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_job(title, department, skills, education, experience, additional):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO jobs
        (job_title, department, required_skills, education,
         experience, additional_requirements)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, department, skills, education, experience, additional))

    conn.commit()
    conn.close()


def get_jobs():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM jobs ORDER BY job_id DESC")
    jobs = cursor.fetchall()

    conn.close()
    return jobs


def add_candidate(name, email, phone, resume_path, job_id, resume_text):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO candidates
        (candidate_name, email, phone, resume_path, job_id, resume_text)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, email, phone, resume_path, job_id, resume_text))

    conn.commit()
    conn.close()


def get_candidates():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM candidates ORDER BY candidate_id DESC")
    candidates = cursor.fetchall()

    conn.close()
    return candidates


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

