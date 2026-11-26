"""Standalone account registration.

The main app (main.py) already includes registration. This file is kept
as a shortcut for creating an account without starting the whole app.

Run: python user_rgisterory.py
"""

import mysql.connector

from data_base import create_tables, is_configured
from login import register_user


if __name__ == "__main__":
    if not is_configured():
        print("MySQL is not set up yet.")
        print("Run this command first: python setup_mysql.py")
    else:
        try:
            create_tables()
            register_user()
        except mysql.connector.Error as exc:
            print("Database error:", exc)
            print("Check that MySQL is running and db_config.json is correct.")
