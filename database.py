import sqlite3

# Connect to the database
conn = sqlite3.connect("quiz.db")
cursor = conn.cursor()


# -----------------------------
# USERS TABLE
# -----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")


# -----------------------------
# QUESTIONS TABLE
# -----------------------------

# Remove old questions table
cursor.execute("DROP TABLE IF EXISTS questions")

# Create questions table
cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    option1 TEXT NOT NULL,
    option2 TEXT NOT NULL,
    option3 TEXT NOT NULL,
    option4 TEXT NOT NULL,
    answer TEXT NOT NULL
)
""")


# -----------------------------
# SAMPLE QUESTIONS
# -----------------------------

questions = [
    (
        "What is the capital of India?",
        "Mumbai",
        "Delhi",
        "Chennai",
        "Kolkata",
        "Delhi"
    ),

    (
        "Which language is used to create the structure of a web page?",
        "Python",
        "HTML",
        "C",
        "Java",
        "HTML"
    ),

    (
        "What does CPU stand for?",
        "Central Processing Unit",
        "Computer Personal Unit",
        "Central Program Utility",
        "Computer Processing Unit",
        "Central Processing Unit"
    ),

    (
        "Which one is a database?",
        "HTML",
        "CSS",
        "SQLite",
        "Python",
        "SQLite"
    ),

    (
        "Which keyword is used to define a function in Python?",
        "function",
        "define",
        "def",
        "fun",
        "def"
    )
]


# Insert questions
cursor.executemany("""
INSERT INTO questions
(question, option1, option2, option3, option4, answer)
VALUES (?, ?, ?, ?, ?, ?)
""", questions)


# -----------------------------
# RESULTS TABLE
# -----------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    score INTEGER NOT NULL,
    total INTEGER NOT NULL
)
""")


# Save changes
conn.commit()

# Close database
conn.close()

print("Database and questions created successfully!")