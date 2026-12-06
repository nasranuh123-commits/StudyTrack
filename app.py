
import streamlit as st

from database import (
    create_connection,
    create_tables,
    register_student,
    login_student,
    register_parent,
    login_parent,
    link_parent_student,
    add_study_session,
    get_student_sessions,
    get_parent_quiz_results,
    get_quiz_questions,
    save_quiz_result
)

# Page settings
st.set_page_config(
    page_title="StudyTrack",
    page_icon="📚",
    layout="wide"
)


# CUSTOM STUDYTRACK DESIGN

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #10172A, #172554);
    color: white;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #312E81, #1E3A8A);
}

[data-testid="stSidebar"] * {
    color: white;
}

h1 {
    color: #A5B4FC !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #C4B5FD !important;
}

p, label {
    color: #E2E8F0;
}

.stButton > button {
    background: linear-gradient(90deg, #6366F1, #8B5CF6);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 24px;
    font-weight: bold;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #4F46E5, #7C3AED);
    color: white;
    border: none;
}

.stTextInput input, .stTextArea textarea {
    border-radius: 10px;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# Connect to database
connection = create_connection()
create_tables(connection)

# Page title
st.title("📚 StudyTrack")
st.subheader("Parent-Student Learning Monitoring System")

# Navigation menu
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a page:",
    [
        "Home",
        "Student Dashboard",
        "Student Registration",
        "Student Login",
        "Parent Registration",
        "Parent Login",
        "Record Study Session",
        "Take Quiz",
        "Parent Dashboard",
        "Student Logout",
        "Parent Logout"
    ]
)

# HOME PAGE

if page == "Home":
    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #4338CA, #7C3AED);
        padding: 35px;
        border-radius: 18px;
        text-align: center;
        margin-bottom: 25px;
    ">
        <h1 style="color: white !important;">
            Welcome to StudyTrack 📚
        </h1>
        <p style="color: white;">
            Your learning journey, monitored and supported.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## Explore StudyTrack")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 🎓 Students")
        st.write("Create an account and record your learning activities.")

    with col2:
        st.markdown("### 📝 Quizzes")
        st.write("Test your knowledge and save your quiz results.")

    with col3:
        st.markdown("### 👨‍👩‍👧 Parents")
        st.write("Monitor linked students' study records and progress.")

    st.markdown("---")
    st.subheader("Your Learning Journey Starts Here")
    st.write(
        "Choose a feature from the navigation menu on the left "
        "to explore StudyTrack."
    )



# STUDENT DASHBOARD
elif page == "Student Dashboard":
    st.header("🎓 Student Dashboard")

    username = st.text_input("Enter your student username")

    if st.button("View My Progress"):
        cursor = connection.cursor()

        cursor.execute(
            "SELECT student_id FROM students WHERE username = ?",
            (username,)
        )

        student = cursor.fetchone()

        if student is None:
            st.error("Student not found.")

        else:
            student_id = student[0]

            cursor.execute(
                "SELECT COUNT(*), COALESCE(SUM(duration_minutes), 0) "
                "FROM study_sessions WHERE student_id = ?",
                (student_id,)
            )

            sessions = cursor.fetchone()

            cursor.execute(
                "SELECT COUNT(*), COALESCE(SUM(score), 0) "
                "FROM quiz_results WHERE student_id = ?",
                (student_id,)
            )

            quizzes = cursor.fetchone()

            col1, col2, col3 = st.columns(3)

            col1.metric("Study Sessions", sessions[0])
            col2.metric("Total Study Time", str(sessions[1]) + " min")
            col3.metric("Correct Quiz Answers", quizzes[1])

            st.success("Your learning progress has been loaded!")


# STUDENT REGISTRATION
elif page == "Student Registration":
    st.header("Student Registration")

    username = st.text_input("Choose a username")
    password = st.text_input("Choose a password", type="password")

    if st.button("Register Student"):
        if username and password:
            if register_student(connection, username, password):
                st.success("Registration successful!")
            else:
                st.error("Username already exists.")
        else:
            st.warning("Please enter both username and password.")

# STUDENT LOGIN
elif page == "Student Login":
    st.header("Student Login")

    username = st.text_input("Student username")
    password = st.text_input("Password", type="password")

    if st.button("Login Student"):
        if username and password:
            if login_student(connection, username, password):
                st.session_state.student_username = username
                st.success("Login successful! Welcome to StudyTrack.")
            else:
                st.error("Incorrect username or password.")
        else:
            st.warning("Please enter your username and password.")

# PARENT REGISTRATION
elif page == "Parent Registration":
    st.header("Parent Registration")

    username = st.text_input("Choose a parent username")
    password = st.text_input("Choose a password", type="password")

    if st.button("Register Parent"):
        if username and password:
            if register_parent(connection, username, password):
                st.success("Parent registration successful!")
            else:
                st.error("Username already exists.")
        else:
            st.warning("Please enter both username and password.")

# PARENT LOGIN
elif page == "Parent Login":
    st.header("Parent Login")

    username = st.text_input("Parent username")
    password = st.text_input("Password", type="password")

    if st.button("Login Parent"):
        if username and password:
            if login_parent(connection, username, password):
                st.session_state.parent_username = username
                st.success("Login successful! Welcome to StudyTrack.")
            else:
                st.error("Incorrect username or password.")
        else:
            st.warning("Please enter your username and password.")

# LINK PARENT TO STUDENT
elif page == "Link Parent to Student":
    st.header("Link Parent to Student")

    parent_username = st.text_input("Parent username")
    student_username = st.text_input("Student username")

    if st.button("Link Accounts"):
        if parent_username and student_username:
            if link_parent_student(
                connection,
                parent_username,
                student_username
            ):
                st.success("Student linked successfully!")
            else:
                st.error("Could not link accounts. Check the usernames.")
        else:
            st.warning("Please enter both usernames.")

# RECORD STUDY SESSION
elif page == "Record Study Session":
    st.header("Record Study Session")

    username = st.text_input("Student username")
    subject = st.text_input("Subject")
    topic = st.text_input("Topic")
    duration = st.number_input(
        "Study duration in minutes",
        min_value=1,
        step=1
    )
    summary = st.text_area("What did you study?")

    if st.button("Save Study Session"):
        if username and subject and topic:
            if add_study_session(
                connection,
                username,
                subject,
                topic,
                duration,
                summary
            ):
                st.success("Study session recorded successfully!")
            else:
                st.error("Student username not found.")
        else:
            st.warning("Please complete the required fields.")

# TAKE QUIZ
elif page == "Take Quiz":
    st.header("Take Quiz")

    username = st.text_input("Student username")

    questions = get_quiz_questions(connection)

    if not questions:
        st.info("No quiz questions are available.")
    elif username:
        answers = []

        for question in questions:
            quiz_id, subject, topic, question_text, correct_answer = question

            st.subheader(subject + " - " + topic)
            st.write(question_text)

            answer = st.text_input(
                "Your answer:",
                key="answer_" + str(quiz_id)
            )

            answers.append(
                (quiz_id, answer, correct_answer)
            )

        if st.button("Submit Quiz"):
            total_correct = 0

            for quiz_id, answer, correct_answer in answers:
                if answer.strip().lower() == correct_answer.strip().lower():
                    total_correct += 1
                    score = 1
                else:
                    score = 0

                save_quiz_result(
                    connection,
                    username,
                    quiz_id,
                    score
                )

            st.success(
                "Quiz completed! Your score is "
                + str(total_correct)
                + " out of "
                + str(len(questions))
            )

    else:
        st.info("Enter your student username to start the quiz.")

# PARENT DASHBOARD

elif page == "Parent Dashboard":
    st.header("👨‍👩‍👧 Parent Dashboard")

    if "parent_username" in st.session_state:

        username = st.session_state.parent_username

        st.write("Welcome,", username)

        records = get_student_sessions(connection, username)

        quiz_records = get_parent_quiz_results(connection, username)

        # STUDY RECORDS
        if records:

            total_sessions = len(records)

            total_minutes = sum(record[3] for record in records)

            linked_students = set(record[0] for record in records)

            col1, col2, col3 = st.columns(3)

            col1.metric("Linked Students", len(linked_students))
            col2.metric("Study Sessions", total_sessions)
            col3.metric("Total Study Time", str(total_minutes) + " min")

            st.markdown("---")

            st.subheader("📚 Student Study Records")

            for record in records:

                with st.container():

                    st.write("**Student:**", record[0])
                    st.write("**Subject:**", record[1])
                    st.write("**Topic:**", record[2])
                    st.write("**Duration:**", record[3], "minutes")
                    st.write("**Summary:**", record[4])
                    st.write("**Date:**", record[5])

                    st.divider()

        else:
            st.info("No study records found for your linked students yet.")

        # QUIZ RESULTS
        st.markdown("---")
        st.subheader("📝 Student Quiz Results")

        if quiz_records:

            total_correct = sum(record[3] for record in quiz_records)

            total_questions = sum(record[4] for record in quiz_records)

            average_percentage = (
                total_correct / total_questions * 100
                if total_questions else 0
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Correct Answers", total_correct)
            col2.metric("Questions Attempted", total_questions)
            col3.metric("Overall Quiz Score", f"{average_percentage:.1f}%")

            for record in quiz_records:

                percentage = (
                    record[3] / record[4] * 100
                    if record[4] else 0
                )

                st.write("**Student:**", record[0])
                st.write("**Subject:**", record[1])
                st.write("**Topic:**", record[2])
                st.write("**Score:**", f"{record[3]} / {record[4]}")

                st.progress(percentage / 100)

                st.write("**Percentage:**", f"{percentage:.1f}%")
                st.write("**Date:**", record[5])

                st.divider()

        else:
            st.info("No quiz results found for your linked students yet.")

    else:
        st.warning("Please log in through the Parent Login page first.")


elif page == "Student Logout":

    st.header("🎓 Student Logout")

    if "student_username" in st.session_state:

        st.write("Goodbye,", st.session_state.student_username)

        if st.button("Logout"):

            del st.session_state.student_username

            st.success("You have logged out successfully!")

    else:
        st.info("No student is currently logged in.")


elif page == "Parent Logout":

    st.header("👨‍👩‍👧 Parent Logout")

    if "parent_username" in st.session_state:

        st.write("Goodbye,", st.session_state.parent_username)

        if st.button("Logout"):

            del st.session_state.parent_username

            st.success("You have logged out successfully!")

    else:
        st.info("No parent is currently logged in.")

# CLOSE CONNECTION
