from flask import Flask, render_template, request, session
import sqlite3

app = Flask(__name__)

# Secret key for sessions
app.secret_key = "online_quiz_secret_key"


# --------------------------------
# DATABASE CONNECTION
# --------------------------------
def get_db_connection():
    conn = sqlite3.connect("quiz.db")
    return conn


# --------------------------------
# HOME PAGE
# --------------------------------
@app.route("/")
def home():
    return render_template("home.html")


# --------------------------------
# REGISTER
# --------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists!"

        conn.close()

        return "Registration successful!"

    return render_template("register.html")


# --------------------------------
# LOGIN
# --------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            session["username"] = username

            return render_template("home.html")

        return "Invalid username or password!"

    return render_template("login.html")


# --------------------------------
# QUIZ
# --------------------------------
@app.route("/quiz", methods=["GET", "POST"])
def quiz():

    # User must be logged in
    if "username" not in session:
        return "Please login before taking the quiz!"

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get all questions
    cursor.execute("SELECT * FROM questions")
    questions = cursor.fetchall()

    # Quiz submitted
    if request.method == "POST":

        score = 0

        for question in questions:

            question_id = question[0]

            # Correct answer column
            correct_answer = question[6]

            # User's answer
            user_answer = request.form.get(
                f"question_{question_id}"
            )

            if user_answer == correct_answer:
                score += 1

        # Logged-in username
        username = session.get("username")

        # Save result
        cursor.execute(
            """
            INSERT INTO results
            (username, score, total)
            VALUES (?, ?, ?)
            """,
            (username, score, len(questions))
        )

        conn.commit()
        conn.close()

        return render_template(
            "results.html",
            score=score,
            total=len(questions)
        )

    conn.close()

    return render_template(
        "quiz.html",
        questions=questions
    )


# --------------------------------
# RESULTS
# --------------------------------
@app.route("/results")
def results():

    # User must be logged in
    if "username" not in session:
        return "Please login to view your results!"

    username = session.get("username")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get only logged-in user's results
    cursor.execute(
        """
        SELECT * FROM results
        WHERE username = ?
        ORDER BY id DESC
        """,
        (username,)
    )

    results = cursor.fetchall()

    conn.close()

    return render_template(
        "results.html",
        results=results
    )


# --------------------------------
# LOGOUT
# --------------------------------
@app.route("/logout")
def logout():

    session.pop("username", None)

    return render_template("home.html")


# --------------------------------
# ADMIN DASHBOARD
# --------------------------------
@app.route("/admin")
def admin():

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get all questions
    cursor.execute("SELECT * FROM questions")
    questions = cursor.fetchall()

    conn.close()

    return render_template(
        "admin.html",
        questions=questions
    )


# --------------------------------
# ADD QUESTION
# --------------------------------
@app.route("/admin/add", methods=["POST"])
def admin_add():

    question = request.form["question"]
    option1 = request.form["option1"]
    option2 = request.form["option2"]
    option3 = request.form["option3"]
    option4 = request.form["option4"]
    answer = request.form["answer"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO questions
        (question, option1, option2, option3, option4, answer)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            question,
            option1,
            option2,
            option3,
            option4,
            answer
        )
    )

    conn.commit()
    conn.close()

    return """
    <h2>Question added successfully!</h2>
    <br>
    <a href="/admin">Back to Admin Dashboard</a>
    <br><br>
    <a href="/quiz">Go to Quiz</a>
    """


# --------------------------------
# DELETE QUESTION
# --------------------------------
@app.route("/admin/delete/<int:question_id>")
def admin_delete(question_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM questions WHERE id = ?",
        (question_id,)
    )

    conn.commit()
    conn.close()

    return """
    <h2>Question deleted successfully!</h2>
    <br>
    <a href="/admin">Back to Admin Dashboard</a>
    """


# --------------------------------
# START APPLICATION
# --------------------------------
if __name__ == "__main__":
    app.run(debug=True)