from database import create_connection, create_tables, register_student, login_student, register_parent, login_parent, link_parent_student, add_study_session, get_student_sessions, get_quiz_questions, add_sample_quiz_questions, save_quiz_result

def display_welcome():
    print("=" * 45)
    print("          WELCOME TO STUDYTRACK")
    print("   Parent-Student Learning Monitoring System")
    print("=" * 45)


def display_menu():
    print("\nPlease select an option:")
    print("1. Student Registration")
    print("2. Student Login")
    print("3. Parent Registration")
    print("4. Parent Login")
    print("5. Link Parent To Student")
    print("6. Record Study Session")
    print("7. Parent Dashboard")
    print("8. Take Quiz")
    print("9. Exit")

def student_registration(connection):
    print("\n--- Student Registration ---")

    username = input("Enter your username: ")
    password = input("Enter your password: ")

    result = register_student(connection, username, password)

    if result:
        print("Registration successful!")
    else:
        print("Username already exists. Please try another one.")

def student_login(connection):
    print("\n--- Student Login ---")

    username = input("Enter your username: ")
    password = input("Enter your password: ")

    result = login_student(connection, username, password)

    if result:
        print("Login successful! Welcome to StudyTrack.")
    else:
        print("Invalid username or password. Please try again.")


def record_study_session(connection):
    print("\n--- Record Study Session ---")

    student_username = input("Enter your username: ")
    subject = input("Enter the subject: ")
    topic = input("Enter the topic: ")
    duration = int(input("Enter study duration in minutes: "))
    summary = input("What did you study? ")

    result = add_study_session(
        connection,
        student_username,
        subject,
        topic,
        duration,
        summary
    )

    if result:
        print("Study session recorded successfully!")
    else:
        print("Student username not found.") 

def take_quiz(connection):
    username = input("Enter your student username: ")

    questions = get_quiz_questions(connection)

    if not questions:
        print("No quiz questions available.")
        return

    total_correct = 0

    for question in questions:
        quiz_id, subject, topic, question_text, correct_answer = question

        print("\nSubject:", subject)
        print("Topic:", topic)
        print("Question:", question_text)

        answer = input("Your answer: ")

        if answer.strip().lower() == correct_answer.strip().lower():
            print("Correct!")
            total_correct += 1
            score = 1
        else:
            print("Incorrect. The correct answer is:", correct_answer)
            score = 0

        save_quiz_result(connection, username, quiz_id, score)

    print("\nQuiz completed!")
    print("Your score:", total_correct, "out of", len(questions))                 

def parent_registration(connection):
    print("\n--- Parent Registration ---")

    username = input("Enter your username: ")
    password = input("Enter your password: ")

    result = register_parent(connection, username, password)

    if result:
        print("Parent registration successful!")
    else:
        print("Username already exists. Please try another one.") 

def parent_login(connection):
    print("\n--- Parent Login ---")

    username = input("Enter your username: ")
    password = input("Enter your password: ")

    result = login_parent(connection, username, password)

    if result:
        print("Login successful! Welcome to StudyTrack.")
    else:
        print("Invalid username or password. Please try again.")

def link_student(connection):
    print("\n--- Link to Student ---")

    parent_username = input("Enter your parent username: ")
    student_username = input("Enter the student's username: ")

    result = link_parent_student(
        connection,
        parent_username,
        student_username
    )

    if result:
        print("Student linked successfully!")
    else:
        print("Could not link student. Check the usernames or existing link.") 

def parent_dashboard(connection):
    print("\n--- Parent Dashboard ---")

    parent_username = input("Enter your parent username: ")

    sessions = get_student_sessions(connection, parent_username)

    if not sessions:
        print("No study sessions found for your linked students.")
        return

    print("\n--- Student Study Records ---")

    for session in sessions:
        print("----------------------------")
        print("Student:", session[0])
        print("Subject:", session[1])
        print("Topic:", session[2])
        print("Duration:", session[3], "minutes")
        print("Summary:", session[4])
        print("Date:", session[5])                                

def main():
    connection = create_connection()
    create_tables(connection)
    add_sample_quiz_questions(connection)


    display_welcome()

    while True:
        display_menu()

        choice = input("\nEnter your choice: ")

        if choice == "1":
            student_registration(connection)

        elif choice == "2":
            student_login(connection)

        elif choice == "3":
            parent_registration(connection)

        elif choice == "4":
            parent_login(connection)

        elif choice == "5":
            link_student(connection)
            

        elif choice == "6":
            record_study_session(connection)

        elif choice == "7":
            parent_dashboard(connection)

        elif choice == "8":
            take_quiz(connection)

        elif choice == "9":
            print("Thank you for using StudyTrack!")
            break           
                
            

        else:
            print("Invalid choice. Please try again.")

    connection.close()        


if __name__ == "__main__":
    main()

