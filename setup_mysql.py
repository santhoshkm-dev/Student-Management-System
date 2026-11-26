"""Create the MySQL database and copy records from students.db.

Run this once:

    python setup_mysql.py

The script asks for the MySQL admin password (hidden), creates a new
database and app user, copies the students and login accounts, and writes
db_config.json for the application. The old students.db file is not changed.
"""

import getpass
import json
import re
import secrets
import sqlite3
import sys
from pathlib import Path

import mysql.connector
from mysql.connector import Error

import data_base

BASE_DIR = Path(__file__).resolve().parent
SQLITE_PATH = BASE_DIR / "students.db"
DEFAULT_DATABASE = "student_management"
DEFAULT_APP_USER = "student_app"
NAME_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")
SYSTEM_DATABASES = {"mysql", "information_schema", "performance_schema", "sys"}


def ask(prompt, default=None):
    suffix = " [" + default + "]" if default else ""
    value = input(prompt + suffix + ": ").strip()
    return value or default


def ask_password(prompt):
    if sys.stdin.isatty():
        return getpass.getpass(prompt)
    return input(prompt)


def read_sqlite_records():
    if not SQLITE_PATH.exists():
        return [], []

    connection = sqlite3.connect(SQLITE_PATH)
    try:
        try:
            students = connection.execute(
                "SELECT id, name, course, mark FROM students ORDER BY id"
            ).fetchall()
        except sqlite3.Error:
            students = []

        try:
            users = connection.execute(
                "SELECT id, username, password_hash FROM users ORDER BY id"
            ).fetchall()
        except sqlite3.Error:
            users = []

        return students, users
    finally:
        connection.close()


def run_setup(host, port, admin_user, admin_password, db_name, app_user=DEFAULT_APP_USER):
    app_password = secrets.token_urlsafe(24)
    students, users = read_sqlite_records()

    admin = mysql.connector.connect(
        host=host,
        port=port,
        user=admin_user,
        password=admin_password,
        connection_timeout=5,
    )
    try:
        with admin.cursor() as cursor:
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS `" + db_name + "` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            for account_host in ("localhost", "127.0.0.1"):
                cursor.execute(
                    "CREATE USER IF NOT EXISTS '" + app_user + "'@'"
                    + account_host + "' IDENTIFIED BY '" + app_password + "'"
                )
                cursor.execute(
                    "ALTER USER '" + app_user + "'@'" + account_host
                    + "' IDENTIFIED BY '" + app_password + "'"
                )
                cursor.execute(
                    "GRANT ALL PRIVILEGES ON `" + db_name + "`.* TO '"
                    + app_user + "'@'" + account_host + "'"
                )
        admin.commit()
    finally:
        admin.close()

    connection = mysql.connector.connect(
        host=host,
        port=port,
        user=app_user,
        password=app_password,
        database=db_name,
        charset="utf8mb4",
        connection_timeout=5,
    )
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(data_base.STUDENTS_TABLE_SQL)
            cursor.execute(data_base.USERS_TABLE_SQL)
            cursor.executemany(
                """
                INSERT INTO students (id, name, course, mark)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    name = VALUES(name),
                    course = VALUES(course),
                    mark = VALUES(mark)
                """,
                students,
            )
            cursor.executemany(
                """
                INSERT INTO users (id, username, password_hash)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    password_hash = VALUES(password_hash)
                """,
                users,
            )
            connection.commit()

            cursor.execute("SELECT COUNT(*) FROM students")
            student_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM users")
            user_count = cursor.fetchone()[0]
        except Error:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()

    config = {
        "host": host,
        "port": port,
        "user": app_user,
        "password": app_password,
        "database": db_name,
    }
    data_base.CONFIG_PATH.write_text(
        json.dumps(config, indent=2) + "\n",
        encoding="utf-8",
    )

    return student_count, user_count


def main():
    print("=== MySQL setup for Student Management System ===")
    print("This copies students and login accounts from students.db")
    print("into a MySQL database. The SQLite file is not changed.\n")

    if not SQLITE_PATH.exists():
        print("Note: students.db was not found; the MySQL tables will be empty.\n")

    host = ask("MySQL host", "127.0.0.1")

    port_text = ask("MySQL port", "3306")
    try:
        port = int(port_text)
    except ValueError:
        print("Port must be a number.")
        return
    if not 1 <= port <= 65535:
        print("Port must be between 1 and 65535.")
        return

    admin_user = ask("MySQL admin username", "root")
    admin_password = ask_password("MySQL admin password: ")

    db_name = ask("New database name", DEFAULT_DATABASE)
    if not NAME_PATTERN.match(db_name) or db_name.lower() in SYSTEM_DATABASES:
        print("Database name can only use letters, digits and underscore,")
        print("and cannot be a MySQL system database.")
        return

    app_user = ask("App database user", DEFAULT_APP_USER)
    if not NAME_PATTERN.match(app_user):
        print("App user name can only use letters, digits and underscore.")
        return
    if app_user.lower() == admin_user.lower() or app_user.lower() == "root":
        print("Please choose a separate app user, not the admin account.")
        return

    if data_base.CONFIG_PATH.exists():
        answer = input("db_config.json already exists. Replace it? (y/n): ")
        if answer.strip().lower() != "y":
            print("Setup cancelled.")
            return

    try:
        student_count, user_count = run_setup(
            host,
            port,
            admin_user,
            admin_password,
            db_name,
            app_user,
        )
    except Error as exc:
        print("\nMySQL error:", exc)
        print("Check the admin username/password and that MySQL is running.")
        return

    print("\nSetup complete.")
    print("Students in MySQL:", student_count)
    print("Accounts in MySQL:", user_count)
    print("Config file:", data_base.CONFIG_PATH)
    print("Next step: python main.py")
    print("The old students.db file was not changed.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSetup cancelled.")
