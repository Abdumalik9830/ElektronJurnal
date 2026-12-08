
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "database.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            class_name TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            grade INTEGER NOT NULL,
            attendance TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db()

    students = conn.execute(
        "SELECT * FROM students"
    ).fetchall()

    grades_count = conn.execute(
        "SELECT COUNT(*) FROM grades"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        students=students,
        grades_count=grades_count
    )


@app.route("/add_student", methods=["POST"])
def add_student():
    fullname = request.form["fullname"]
    class_name = request.form["class_name"]

    conn = get_db()

    conn.execute(
        "INSERT INTO students (fullname, class_name) VALUES (?, ?)",
        (fullname, class_name)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/delete_student/<int:id>")
def delete_student(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM grades WHERE student_id = ?", (id,)
    )

    conn.execute(
        "DELETE FROM students WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/add_grade", methods=["POST"])
def add_grade():
    student_id = request.form["student_id"]
    subject = request.form["subject"]
    grade = request.form["grade"]
    attendance = request.form["attendance"]

    conn = get_db()

    conn.execute("""
        INSERT INTO grades
        (student_id, subject, grade, attendance)
        VALUES (?, ?, ?, ?)
    """, (student_id, subject, grade, attendance))

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/project_estimation")
def project_estimation():
    return render_template("estimation.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
