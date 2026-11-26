"""MySQL database access for the student management application."""

import json
from pathlib import Path

import mysql.connector
from mysql.connector import IntegrityError
from mysql.connector.constants import ClientFlag

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "db_config.json"
CHARSET = "utf8mb4"

STUDENTS_TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS students (
        id INT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        course VARCHAR(100) NOT NULL,
        mark INT NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""

USERS_TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS users (
        id INT PRIMARY KEY AUTO_INCREMENT,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""


class ConfigError(Exception):
    """Raised when db_config.json is missing or invalid."""


def is_configured():
    return CONFIG_PATH.exists()


def load_config():
    if not CONFIG_PATH.exists():
        raise ConfigError("MySQL is not set up yet. Run: python setup_mysql.py")

    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(
            "db_config.json is invalid. Run setup_mysql.py again."
        ) from exc

    required = ("host", "port", "user", "password", "database")
    if any(key not in config for key in required):
        raise ConfigError(
            "db_config.json is incomplete. Run setup_mysql.py again."
        )

    return config


def get_connection():
    config = load_config()
    return mysql.connector.connect(
        host=config["host"],
        port=int(config["port"]),
        user=config["user"],
        password=config["password"],
        database=config["database"],
        charset=CHARSET,
        connection_timeout=5,
        client_flags=[ClientFlag.FOUND_ROWS],
    )


def create_tables():
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(STUDENTS_TABLE_SQL)
            cursor.execute(USERS_TABLE_SQL)
        connection.commit()
    finally:
        connection.close()


# ----------------------------
# Students
# ----------------------------

def add_student(student_id, name, course, mark):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO students (id, name, course, mark) VALUES (%s, %s, %s, %s)",
                (student_id, name, course, mark),
            )
        connection.commit()
        return True
    except IntegrityError:
        return False
    finally:
        connection.close()


def get_all_students():
    connection = get_connection()
    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT id, name, course, mark FROM students ORDER BY id"
            )
            return cursor.fetchall()
    finally:
        connection.close()


def get_student(student_id):
    connection = get_connection()
    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT id, name, course, mark FROM students WHERE id = %s",
                (student_id,),
            )
            return cursor.fetchone()
    finally:
        connection.close()


def search_students(keyword):
    pattern = "%" + keyword + "%"
    connection = get_connection()
    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                """
                SELECT id, name, course, mark
                FROM students
                WHERE name LIKE %s
                   OR course LIKE %s
                   OR CAST(id AS CHAR) LIKE %s
                ORDER BY id
                """,
                (pattern, pattern, pattern),
            )
            return cursor.fetchall()
    finally:
        connection.close()


def update_student(student_id, name, course, mark):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE students
                SET name = %s, course = %s, mark = %s
                WHERE id = %s
                """,
                (name, course, mark, student_id),
            )
            matched = cursor.rowcount
        connection.commit()
        return matched > 0
    finally:
        connection.close()


def delete_student(student_id):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM students WHERE id = %s",
                (student_id,),
            )
            deleted = cursor.rowcount
        connection.commit()
        return deleted > 0
    finally:
        connection.close()


# ----------------------------
# Users
# ----------------------------

def count_users():
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM users")
            return cursor.fetchone()[0]
    finally:
        connection.close()


def get_user(username):
    connection = get_connection()
    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT id, username, password_hash FROM users WHERE username = %s",
                (username,),
            )
            return cursor.fetchone()
    finally:
        connection.close()


def create_user(username, password_hash):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, password_hash),
            )
        connection.commit()
        return True
    except IntegrityError:
        return False
    finally:
        connection.close()
