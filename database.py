import sqlite3
import hashlib
import secrets

def create_connection():
    connection = sqlite3.connect("studytrack.db")

    return connection

def create_tables(connection):
    connection.execute("PRAGMA foreign_keys = ON")

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS parents (
            parent_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS parent_student (
            parent_id INTEGER,
            student_id INTEGER,
            PRIMARY KEY (parent_id, student_id),
            FOREIGN KEY (parent_id) REFERENCES parents(parent_id),
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS study_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            duration_minutes INTEGER NOT NULL,
            summary TEXT,
            session_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS quizzes (
            quiz_id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            question TEXT NOT NULL,
            correct_answer TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS quiz_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            quiz_id INTEGER,
            score INTEGER NOT NULL,
            result_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (quiz_id) REFERENCES quizzes(quiz_id)
        );
    """)

    connection.commit() 


def register_student(connection, username, password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    stored_password = salt + "$" + password_hash

    try:
        connection.execute(
            "INSERT INTO students (username, password) VALUES (?, ?)",
            (username, stored_password)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False 

def register_parent(connection, username, password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    stored_password = salt + "$" + password_hash

    try:
        connection.execute(
            "INSERT INTO parents (username, password) VALUES (?, ?)",
            (username, stored_password)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False  

def link_parent_student(connection, parent_username, student_username):
    cursor = connection.cursor()

    cursor.execute(
        "SELECT parent_id FROM parents WHERE username = ?",
        (parent_username,)
    )
    parent = cursor.fetchone()

    cursor.execute(
        "SELECT student_id FROM students WHERE username = ?",
        (student_username,)
    )
    student = cursor.fetchone()

    if parent is None or student is None:
        return False

    try:
        cursor.execute(
            "INSERT INTO parent_student (parent_id, student_id) VALUES (?, ?)",
            (parent[0], student[0])
        )
        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False  

def add_study_session(connection, student_username, subject, topic, duration, summary):
    cursor = connection.cursor()

    cursor.execute(
        "SELECT student_id FROM students WHERE username = ?",
        (student_username,)
    )

    student = cursor.fetchone()

    if student is None:
        return False

    cursor.execute(
        """INSERT INTO study_sessions
        (student_id, subject, topic, duration_minutes, summary, session_date)
        VALUES (?, ?, ?, ?, ?, DATE('now'))""",
        (student[0], subject, topic, duration, summary)
    )

    connection.commit()
    return True   

def get_student_sessions(connection, parent_username):
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT students.username,
               study_sessions.subject,
               study_sessions.topic,
               study_sessions.duration_minutes,
               study_sessions.summary,
               study_sessions.session_date
        FROM parent_student
        JOIN parents ON parent_student.parent_id = parents.parent_id
        JOIN students ON parent_student.student_id = students.student_id
        JOIN study_sessions ON students.student_id = study_sessions.student_id
        WHERE parents.username = ?
        ORDER BY study_sessions.session_id DESC
        """,
        (parent_username,)
    )

    return cursor.fetchall()

def get_parent_quiz_results(connection, parent_username):

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            students.username,
            quizzes.subject,
            quizzes.topic,
            SUM(quiz_results.score),
            COUNT(quiz_results.result_id),
            quiz_results.result_date

        FROM quiz_results

        JOIN students
            ON quiz_results.student_id = students.student_id

        JOIN quizzes
            ON quiz_results.quiz_id = quizzes.quiz_id

        JOIN parent_student
            ON students.student_id = parent_student.student_id

        JOIN parents
            ON parent_student.parent_id = parents.parent_id

        WHERE parents.username = ?

        GROUP BY
            students.username,
            quizzes.subject,
            quizzes.topic,
            quiz_results.result_date

        ORDER BY quiz_results.result_date DESC
        """,
        (parent_username,)
    )

    return cursor.fetchall()     

def get_quiz_questions(connection):
    cursor = connection.cursor()

    cursor.execute(
        "SELECT quiz_id, subject, topic, question, correct_answer FROM quizzes"
    )

    return cursor.fetchall()

def add_sample_quiz_questions(connection):
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM quizzes")
    count = cursor.fetchone()[0]

    if count == 0:
        questions = [
            ("Mathematics", "Algebra", "What is 2 + 2?", "4"),
            ("Science", "Biology", "What is the basic unit of life?", "cell"),
            ("Mathematics", "Multiplication", "What is 5 multiplied by 3?", "15")
        ]

        cursor.executemany(
            "INSERT INTO quizzes (subject, topic, question, correct_answer) VALUES (?, ?, ?, ?)",
            questions
        )

        connection.commit()   

def save_quiz_result(connection, student_username, quiz_id, score):
    cursor = connection.cursor()

    cursor.execute(
        "SELECT student_id FROM students WHERE username = ?",
        (student_username,)
    )

    student = cursor.fetchone()

    if student is None:
        return False

    cursor.execute(
        """
        INSERT INTO quiz_results (student_id, quiz_id, score, result_date)
        VALUES (?, ?, ?, DATE('now'))
        """,
        (student[0], quiz_id, score)
    )

    connection.commit()
    return True                                 
        
def login_student(connection, username, password):
    cursor = connection.execute(
        "SELECT password FROM students WHERE username = ?",
        (username,)
    )

    result = cursor.fetchone()

    if result is None:
        return False

    stored_password = result[0]

    salt, saved_hash = stored_password.split("$")

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    return secrets.compare_digest(password_hash, saved_hash) 

def login_parent(connection, username, password):
    cursor = connection.execute(
        "SELECT password FROM parents WHERE username = ?",
        (username,)
    )

    result = cursor.fetchone()

    if result is None:
        return False

    stored_password = result[0]

    salt, saved_hash = stored_password.split("$")

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    return secrets.compare_digest(password_hash, saved_hash)            

if __name__ == "__main__":
    connection = create_connection()
    create_tables(connection)

    print("Database connected and tables created successfully!")

    connection.close()