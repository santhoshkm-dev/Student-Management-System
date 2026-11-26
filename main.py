"""Student Management System - command-line application."""

import mysql.connector

import data_base as db
import login

SETUP_HINT = "Run this command first: python setup_mysql.py"


def ask_text(prompt, default=None):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        if default is not None:
            return default
        print("This field cannot be empty.")


def ask_int(prompt, minimum=None, maximum=None, default=None):
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default

        try:
            value = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue

        if minimum is not None and value < minimum:
            print("The number must be at least " + str(minimum) + ".")
            continue
        if maximum is not None and value > maximum:
            print("The number must be at most " + str(maximum) + ".")
            continue

        return value


def print_students(students):
    print("\n" + "|" + "-" * 55 + "|")
    print(f"{'ID':<6}{'Name':<22}{'Course':<18}{'Mark':>6}")
    print("-" * 55)
    for student in students:
        print(
            f"{student['id']:<6}"
            f"{student['name'][:21]:<22}"
            f"{student['course'][:17]:<18}"
            f"{student['mark']:>6}"
        )
    print("-" * 55)


def add_student_flow():
    print("\n--- Add student ---")
    student_id = ask_int("Student ID: ", minimum=1)
    name = ask_text("Name: ")
    course = ask_text("Course: ")
    mark = ask_int("Mark (0-100): ", minimum=0, maximum=100)

    if db.add_student(student_id, name, course, mark):
        print("\nStudent added successfully.")
    else:
        print("\nA student with that ID already exists. Try again.")


def view_students_flow():
    students = db.get_all_students()
    if not students:
        print("\nNo students found.")
        return

    print_students(students)
    marks = [student["mark"] for student in students]
    average = sum(marks) / len(marks)
    print(
        "Total: "
        + str(len(students))
        + " student(s) | Average mark: "
        + f"{average:.1f}"
    )


def search_students_flow():
    keyword = ask_text("Search by ID, name or course: ")
    results = db.search_students(keyword)
    if not results:
        print("\nNo matching students found.")
        return

    print("\n" + str(len(results)) + " result(s):")
    print_students(results)


def update_student_flow():
    print("\n--- Update student ---")
    student_id = ask_int("Student ID: ", minimum=1)
    student = db.get_student(student_id)
    if student is None:
        print("Student not found.")
        return

    print("Press Enter to keep the current value.")
    name = ask_text("Name [" + student["name"] + "]: ", default=student["name"])
    course = ask_text(
        "Course [" + student["course"] + "]: ",
        default=student["course"],
    )
    mark = ask_int(
        "Mark [" + str(student["mark"]) + "]: ",
        minimum=0,
        maximum=100,
        default=student["mark"],
    )

    if db.update_student(student_id, name, course, mark):
        print("Student updated.")
    else:
        print("Student not found.")


def delete_student_flow():
    print("\n--- Delete student ---")
    student_id = ask_int("Student ID: ", minimum=1)
    student = db.get_student(student_id)
    if student is None:
        print("Student not found.")
        return

    print_students([student])
    answer = input("Delete this student? (y/n): ").strip().lower()
    if answer == "y":
        if db.delete_student(student_id):
            print("Student deleted.")
        else:
            print("Student not found.")
    else:
        print("Delete cancelled.")


def print_main_menu():
    print("\n" + "=" * 40)
    print(" MAIN MENU")
    print("=" * 40)
    print("1. Add student")
    print("2. View all students")
    print("3. Search students")
    print("4. Update student")
    print("5. Delete student")
    print("6. Exit")


def main():
    db.create_tables()

    username = login.login_menu()
    if username is None:
        print("Goodbye.")
        return

    while True:
        print_main_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            add_student_flow()
        elif choice == "2":
            view_students_flow()
        elif choice == "3":
            search_students_flow()
        elif choice == "4":
            update_student_flow()
        elif choice == "5":
            delete_student_flow()
        elif choice == "6":
            print("Goodbye, " + username + ".")
            return
        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


def start():
    if not db.is_configured():
        print("MySQL is not set up yet.")
        print(SETUP_HINT)
        return

    try:
        main()
    except db.ConfigError as exc:
        print(exc)
        print(SETUP_HINT)
    except mysql.connector.Error as exc:
        print("Database error:", exc)
        print("Check that MySQL is running and db_config.json is correct.")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")


if __name__ == "__main__":
    start()
