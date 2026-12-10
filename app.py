from flask import Flask, render_template
import sqlite3
import database



app = Flask(__name__) 


def get_quiz_data():
    database.buat_tabel()

    conn = sqlite3.connect(database.DB)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    quiz_count = c.execute("SELECT COUNT(*) FROM quizzes").fetchone()[0]
    if quiz_count == 0:
        database.isi_data()
        conn = sqlite3.connect(database.DB)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

    quizzes = c.execute("""
        SELECT quizzes.id, quizzes.name, quizzes.description,
               COUNT(questions.id) AS question_count
        FROM quizzes
        LEFT JOIN questions ON questions.quiz_id = quizzes.id
        GROUP BY quizzes.id, quizzes.name, quizzes.description
        ORDER BY quizzes.id
    """).fetchall()

    conn.close()
    return quizzes


@app.route("/")
def index():
    quizzes = get_quiz_data()
    return render_template("index.html", quizzes=quizzes)


@app.route("/quiz")
def quiz():
    quizzes = get_quiz_data()
    return render_template("quiz.html", quizzes=quizzes)


@app.route("/quiz/<int:quiz_id>")
def take_quiz(quiz_id):
    quizzes = get_quiz_data()

    conn = sqlite3.connect(database.DB)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    selected_quiz = c.execute(
        "SELECT id, name, description FROM quizzes WHERE id = ?",
        (quiz_id,),
    ).fetchone()
    questions = c.execute(
        """
        SELECT id, question, correct, wrong1, wrong2, wrong3
        FROM questions
        WHERE quiz_id = ?
        """,
        (quiz_id,),
    ).fetchall()
    questions = [dict(question) for question in questions]
    conn.close()

    if selected_quiz is None:
        return render_template("quiz.html", quizzes=quizzes, error="Quiz tidak ditemukan."), 404

    return render_template(
        "quiz.html",
        quizzes=quizzes,
        selected_quiz=selected_quiz,
        questions=questions,
    )


if __name__ == "__main__":
    app.run(debug=True)