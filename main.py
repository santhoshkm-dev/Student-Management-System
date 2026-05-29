import data_base as db
import login 


# ----------------------------
# CREATE TABLE
# ----------------------------

db.create_table()


# ----------------------------
# LOGIN SYSTEM
# ----------------------------

user = login.Login()

if user.authenticate():

    while True:

        print("\n" + "=" * 30)
        print(" STUDENT MANAGEMENT SYSTEM ")
        print("=" * 30)

        print("1. Add Student")
        print("2. Show Students")
        print("3. Search Student")
        print("4. Update Student")
        print("5. Delete Student")
        print("6. Exit")

        choice = input("\nEnter your choice: ")


        # ----------------------------
        # ADD STUDENT
        # ----------------------------

        if choice == "1":

            try:

                student_id = int(input("Enter ID: "))
                name = input("Enter Name: ")
                course = input("Enter Course: ")
                mark = int(input("Enter Mark: "))

                db.add_student(
                    student_id,
                    name,
                    course,
                    mark
                )

            except ValueError:
                print("\n❌ Invalid input")


        # ----------------------------
        # SHOW STUDENTS
        # ----------------------------

        elif choice == "2":

            students = db.show_students()

            if not students:
                print("\n📂 No students found")

            else:

                print("\n--- STUDENTS ---")

                for student in students:

                    print(
                        f"ID: {student[0]} | "
                        f"Name: {student[1]} | "
                        f"Course: {student[2]} | "
                        f"Mark: {student[3]}"
                    )


        # ----------------------------
        # SEARCH STUDENT
        # ----------------------------

        elif choice == "3":

            name = input("Enter student name to search: ")

            students = db.search_student(name)

            if not students:
                print("\n❌ No student found")

            else:

                print("\n--- SEARCH RESULTS ---")

                for student in students:

                    print(
                        f"ID: {student[0]} | "
                        f"Name: {student[1]} | "
                        f"Course: {student[2]} | "
                        f"Mark: {student[3]}"
                    )


        # ----------------------------
        # UPDATE STUDENT
        # ----------------------------

        elif choice == "4":

            try:

                student_id = int(input("Enter student ID: "))
                new_mark = int(input("Enter new mark: "))

                db.update_student(
                    student_id,
                    new_mark
                )

            except ValueError:
                print("\n❌ Invalid input")


        # ----------------------------
        # DELETE STUDENT
        # ----------------------------

        elif choice == "5":

            try:

                student_id = int(input("Enter student ID: "))

                db.delete_student(student_id)

            except ValueError:
                print("\n❌ Invalid input")


        # ----------------------------
        # EXIT
        # ----------------------------

        elif choice == "6":

            print("\n👋 Exiting system...")
            break


        else:
            print("\n❌ Invalid choice")