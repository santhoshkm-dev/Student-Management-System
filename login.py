"""Account registration and login for the student management system."""

import getpass
import hashlib
import secrets
import sys

import data_base as db

PASSWORD_ITERATIONS = 120_000
MAX_LOGIN_ATTEMPTS = 3


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        PASSWORD_ITERATIONS,
    ).hex()
    return salt + "$" + digest


def verify_password(password, stored_hash):
    try:
        salt, digest = stored_hash.split("$", 1)
        check = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            PASSWORD_ITERATIONS,
        ).hex()
    except (AttributeError, ValueError):
        return False
    return secrets.compare_digest(check, digest)


def ask_password(prompt):
    if sys.stdin.isatty():
        return getpass.getpass(prompt)
    return input(prompt)


def register_user():
    print("\n--- Create account ---")
    username = input("Username (at least 3 characters): ").strip()
    if len(username) < 3:
        print("Username must be at least 3 characters.")
        return None
    if db.get_user(username) is not None:
        print("That username is already taken.")
        return None

    password = ask_password("Password (at least 4 characters): ")
    if len(password) < 4:
        print("Password must be at least 4 characters.")
        return None

    confirm = ask_password("Confirm password: ")
    if password != confirm:
        print("Passwords do not match.")
        return None

    if db.create_user(username, hash_password(password)):
        print("Account created. You can log in now.")
        return username

    print("Could not create the account. Please try again.")
    return None


def login():
    for attempt in range(1, MAX_LOGIN_ATTEMPTS + 1):
        print("\nLogin attempt " + str(attempt) + " of " + str(MAX_LOGIN_ATTEMPTS))
        username = input("Username: ").strip()
        password = ask_password("Password: ")

        user = db.get_user(username)
        if user is not None and verify_password(password, user["password_hash"]):
            print("\nWelcome, " + username + "!")
            return username

        print("Invalid username or password.")

    print("Too many failed attempts.")
    return None


def login_menu():
    if db.count_users() == 0:
        print("\nNo accounts found. Create the first account to continue.")
        register_user()

    while True:
        print("\n" + "=" * 40)
        print(" STUDENT MANAGEMENT SYSTEM")
        print("=" * 40)
        print("1. Login")
        print("2. Create account")
        print("3. Exit")
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            username = login()
            if username is not None:
                return username
        elif choice == "2":
            register_user()
        elif choice == "3":
            return None
        else:
            print("Invalid choice. Please enter 1, 2 or 3.")
