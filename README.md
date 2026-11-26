# Student Management System

A beginner-friendly command-line application built with **Python** and **MySQL**. It manages student records with a login system, data validation, and full CRUD operations.

The project used SQLite before. Now it uses MySQL. Your old records are copied into MySQL by a setup script, and the old `students.db` file is kept as a backup.

## Features

- First-run account creation, then login with up to 3 attempts
- Passwords stored as salted PBKDF2 hashes, never as plain text
- Add, view, search, update and delete students
- Search by ID, name or course
- Validation for empty fields, duplicate IDs and marks outside 0-100
- Confirmation before deleting a record
- Student count and average mark in the list view

## What you need

1. **Python 3.8 or newer**
2. **MySQL Server 8.0** installed and running on your computer
3. The MySQL connector package for Python

Install the connector once:

```bash
pip install mysql-connector-python
```

Or, from the project folder:

```bash
pip install -r requirements.txt
```

## How to move your data to MySQL (run once)

The old data lives in `students.db` (SQLite). The setup script reads it and copies everything into MySQL. It does **not** change or delete `students.db`.

### Step 1: Open a terminal in the project folder

```bash
cd "C:\Users\Santhosh KM\Desktop\Student-Management-System"
```

### Step 2: Run the setup script

```bash
python setup_mysql.py
```

The script asks a few questions. Press **Enter** to use the value in brackets.

| Question | What to type |
| --- | --- |
| MySQL host | Press Enter for `127.0.0.1` |
| MySQL port | Press Enter for `3306` |
| MySQL admin username | Press Enter for `root`, or your own admin name |
| MySQL admin password | Your MySQL password. It stays hidden while you type. |
| New database name | Press Enter for `student_management` |
| App database user | Press Enter for `student_app` |

The admin password is only used during setup. It is **not** saved to any file.

### Step 3: Read the result

When setup finishes you will see something like:

```
Setup complete.
Students in MySQL: 3
Accounts in MySQL: 1
Config file: ...\Student-Management-System\db_config.json
Next step: python main.py
The old students.db file was not changed.
```

### Step 4: Start the app

```bash
python main.py
```

Log in with the **same username and password** you used before. Your student records and account were copied, so nothing is lost.

## What the setup script creates

- A MySQL database named `student_management` (or the name you choose)
- A separate MySQL user `student_app` with a random password, used only by this app
- A `students` table with the same 3 records from SQLite
- A `users` table with the same login account and password hash
- A file named `db_config.json` that tells the app how to connect

The app connects with `student_app`, not with the MySQL root account. That is safer.

## Important: keep `db_config.json` private

`db_config.json` stores the password for the `student_app` MySQL user. Do not upload it to GitHub or share it. It is already listed in `.gitignore`, so Git will skip it.

If you delete `db_config.json`, the app cannot connect. Run `python setup_mysql.py` again to create a new one.

## Your data is safe

- `students.db` is only read by the setup script. It is never modified.
- You can keep `students.db` as a backup.
- Running setup again copies the records again and replaces `db_config.json`.
- The setup script asks before replacing an existing `db_config.json`.

## Project structure

```
Student-Management-System/
├── main.py              menu and student workflows
├── data_base.py         MySQL connection, tables and CRUD functions
├── login.py             registration, password hashing and login
├── setup_mysql.py       one-time MySQL setup and data copy
├── user_rgisterory.py   standalone registration shortcut
├── db_config.json       MySQL settings (created by setup, keep private)
├── students.db          old SQLite data, kept as a backup
├── requirements.txt     Python packages needed
└── README.md
```

## Create another account without starting the app

```bash
python user_rgisterory.py
```

## Troubleshooting

**"MySQL is not set up yet"**
You have not run the setup script, or `db_config.json` is missing.
Run `python setup_mysql.py`.

**"Access denied for user ..."**
The admin username or password was wrong. Run `python setup_mysql.py` again and type the MySQL root password carefully.

**"Can't connect to MySQL server"**
MySQL is not running. Start the MySQL service (on Windows: Services -> MySQL80 -> Start), then try again.

**"No module named mysql"**
The connector is missing. Run `pip install mysql-connector-python`.

**Changed your MySQL root password?**
The app does not use the root password, so it still works. Only run setup again if you changed the `student_app` password or the database details.

**Forgot the app password?**
The login password cannot be reset from the menu yet. Create a new account with `python user_rgisterory.py`, or ask for a reset feature.

## Concepts used

- Functions and modules
- Loops, conditionals and input validation
- Dictionaries through MySQL dictionary cursors
- MySQL CRUD with parameterized SQL (`%s` placeholders)
- Exception handling with `try/except` and `try/finally`
- Password hashing with `hashlib` and `secrets`
- Reading old SQLite data and copying it to MySQL

## Author

**Santhosh KM** - BCA Student | Python Backend Learner
