
from flask import Flask, request, redirect, url_for, session, render_template_string
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "student-management-secret")

DATABASE = "students.db"

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll TEXT UNIQUE NOT NULL,
                course TEXT NOT NULL,
                email TEXT,
                phone TEXT
            )
        """)

initialize_database()

PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>Student Management System</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
    font-family: Arial;
    background: #eef2f7;
    margin: 0;
    padding: 20px;
}
.container {
    max-width: 950px;
    margin: auto;
    background: white;
    padding: 25px;
    border-radius: 12px;
}
h1 { color: #243b64; }
input {
    padding: 11px;
    margin: 6px;
    border: 1px solid #ccc;
    border-radius: 5px;
}
button {
    padding: 11px 18px;
    background: #2457d6;
    color: white;
    border: none;
    border-radius: 5px;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 20px;
}
td, th {
    padding: 11px;
    border: 1px solid #ddd;
    text-align: left;
}
th { background: #2457d6; color: white; }
a { color: #d22; }
</style>
</head>
<body>
<div class="container">
<h1>Student Management System</h1>
<p>Admin Dashboard | Manage Student Records</p>

<form action="/add" method="POST">
<h3>Add New Student</h3>
<input name="name" placeholder="Student Name" required>
<input name="roll" placeholder="Roll Number" required>
<input name="course" placeholder="Course" required>
<input name="email" type="email" placeholder="Email">
<input name="phone" placeholder="Phone">
<button type="submit">Add Student</button>
</form>

<hr>

<h3>Student Records ({{ students|length }})</h3>

<form method="GET">
<input name="search" placeholder="Search by name or roll number">
<button type="submit">Search</button>
<a href="/">Show All</a>
</form>

<table>
<tr>
<th>ID</th>
<th>Name</th>
<th>Roll</th>
<th>Course</th>
<th>Email</th>
<th>Phone</th>
<th>Action</th>
</tr>

{% for s in students %}
<tr>
<td>{{ s.id }}</td>
<td>{{ s.name }}</td>
<td>{{ s.roll }}</td>
<td>{{ s.course }}</td>
<td>{{ s.email }}</td>
<td>{{ s.phone }}</td>
<td><a href="/delete/{{ s.id }}"
onclick="return confirm('Delete this student?')">Delete</a></td>
</tr>
{% endfor %}
</table>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    search = request.args.get("search", "").strip()

    with get_db() as db:
        if search:
            students = db.execute(
                """SELECT * FROM students
                WHERE name LIKE ? OR roll LIKE ?
                ORDER BY id DESC""",
                (f"%{search}%", f"%{search}%")
            ).fetchall()
        else:
            students = db.execute(
                "SELECT * FROM students ORDER BY id DESC"
            ).fetchall()

    return render_template_string(PAGE, students=students)

@app.route("/add", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    roll = request.form.get("roll", "").strip()
    course = request.form.get("course", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()

    if not name or not roll or not course:
        return "Name, Roll and Course are required.", 400

    try:
        with get_db() as db:
            db.execute(
                """INSERT INTO students
                (name, roll, course, email, phone)
                VALUES (?, ?, ?, ?, ?)""",
                (name, roll, course, email, phone)
            )
    except sqlite3.IntegrityError:
        return "This roll number already exists. Go back and try again.", 400

    return redirect(url_for("home"))

@app.route("/delete/<int:student_id>")
def delete_student(student_id):
    with get_db() as db:
        db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=False)
