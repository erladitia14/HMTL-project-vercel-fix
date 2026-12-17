import os
import shutil
import sqlite3
import tempfile

BUNDLED_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz.db")

if os.environ.get("VERCEL"):
    DB = os.path.join(tempfile.gettempdir(), "quiz.db")
    if not os.path.exists(DB) and os.path.exists(BUNDLED_DB):
        shutil.copyfile(BUNDLED_DB, DB)
else:
    DB = BUNDLED_DB


def buat_tabel():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS quizzes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT NOT NULL
    )''')

    quiz_columns = {row[1] for row in c.execute("PRAGMA table_info(quizzes)")}
    if "description" not in quiz_columns:
        c.execute("ALTER TABLE quizzes ADD COLUMN description TEXT NOT NULL DEFAULT ''")

    c.execute('''CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quiz_id INTEGER NOT NULL,
        question TEXT NOT NULL,
        correct TEXT NOT NULL,
        wrong1 TEXT NOT NULL,
        wrong2 TEXT NOT NULL,
        wrong3 TEXT NOT NULL,
        FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
    )''')

    conn.commit()
    conn.close()


def isi_data():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    quizzes = [
        ("Python Basics", "Soal dasar pemrograman Python."),
        ("Web Dasar", "Soal HTML, CSS, dan Flask."),
    ]

    c.execute("DELETE FROM questions")
    c.execute("DELETE FROM quizzes")

    c.executemany(
        "INSERT INTO quizzes (name, description) VALUES (?, ?)",
        quizzes,
    )

    python_quiz_id = c.execute(
        "SELECT id FROM quizzes WHERE name = ?", ("Python Basics",)
    ).fetchone()[0]

    web_quiz_id = c.execute(
        "SELECT id FROM quizzes WHERE name = ?", ("Web Dasar",)
    ).fetchone()[0]

    questions = [
        (python_quiz_id, "Apa nama tipe data untuk bilangan bulat di Python?", "int", "float", "str", "bool"),
        (python_quiz_id, "Fungsi bawaan untuk menampilkan teks ke layar adalah?", "print()", "input()", "type()", "len()"),
        (python_quiz_id, "Simbol yang digunakan untuk memberi komentar satu baris di Python adalah?", "#", "//", "<!-- -->", "*"),
        (python_quiz_id, "Operator untuk menguji kesamaan dua nilai adalah?", "==", "=", "!=", "<="),
        (web_quiz_id, "Tag HTML yang digunakan untuk membuat paragraf adalah?", "<p>", "<h1>", "<div>", "<span>"),
        (web_quiz_id, "Properti CSS untuk mengubah warna teks adalah?", "color", "background", "font-size", "border"),
        (web_quiz_id, "Tag HTML untuk membuat tautan adalah?", "<a>", "<link>", "<ul>", "<img>"),
        (web_quiz_id, "Framework Python yang umum digunakan untuk membuat web adalah?", "Flask", "NumPy", "Pandas", "PyTorch"),
    ]

    c.executemany(
        "INSERT INTO questions (quiz_id, question, correct, wrong1, wrong2, wrong3) VALUES (?, ?, ?, ?, ?, ?)",
        questions,
    )

    conn.commit()
    conn.close()