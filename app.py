import os, csv, io
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from config import SECRET_KEY, TEACHER_USERNAME, TEACHER_PASSWORD
from predict import predict_student

app = Flask(__name__)
app.secret_key = SECRET_KEY

DATA_DIR = os.path.join(os.path.dirname(__file__), "dataset")
DATA_FILE = os.path.join(DATA_DIR, "students.csv")
FIELDS = ["student_id", "name", "class_name", "subject", "previous_marks",
          "internal1", "internal2", "assignments", "project", "prelims",
          "predicted_marks", "performance"]

def ensure_data():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()

def read_students():
    ensure_data()
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_students(rows):
    ensure_data()
    with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("teacher_logged_in"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == TEACHER_USERNAME and password == TEACHER_PASSWORD:
            session["teacher_logged_in"] = True
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    rows = read_students()
    unique_students = len(set(r["student_id"] for r in rows))
    good = sum(1 for r in rows if r["performance"] == "Good")
    average = sum(1 for r in rows if r["performance"] == "Average")
    risk = sum(1 for r in rows if r["performance"] == "At Risk")
    return render_template("dashboard.html", total=unique_students, subjects=5,
                           good=good, average=average, risk=risk, rows=rows[-5:])

@app.route("/students")
@login_required
def students():
    q = request.args.get("q", "").strip().lower()
    all_rows = read_students()
    # Show each student once, even when they have marks for multiple subjects.
    unique = {}
    for row in all_rows:
        unique.setdefault(row["student_id"], row)
    rows = list(unique.values())
    if q:
        rows = [r for r in rows if q in r["name"].lower() or q in r["student_id"].lower()]
    return render_template("student_list.html", rows=rows)

@app.route("/students/add", methods=["GET", "POST"])
@login_required
def add_student():
    if request.method == "POST":
        sid = request.form.get("student_id", "").strip()
        name = request.form.get("name", "").strip()
        class_name = request.form.get("class_name", "12th").strip()
        if not sid or not name:
            flash("Student ID and name are required.")
            return redirect(url_for("add_student"))
        rows = read_students()
        if any(r["student_id"] == sid for r in rows):
            flash("This Student ID already exists. Add marks from the marks page.")
            return redirect(url_for("add_student"))
        rows.append(dict.fromkeys(FIELDS, ""))
        rows[-1].update({"student_id": sid, "name": name, "class_name": class_name,
                         "subject": "", "performance": ""})
        write_students(rows)
        flash("Student added successfully.")
        return redirect(url_for("students"))
    return render_template("add_student.html")

@app.route("/students/<student_id>/marks", methods=["GET", "POST"])
@login_required
def marks(student_id):
    rows = read_students()
    student = next((r for r in rows if r["student_id"] == student_id), None)
    if not student:
        flash("Student not found.")
        return redirect(url_for("students"))
    if request.method == "POST":
        subject = request.form.get("subject", "")
        try:
            values = {key: float(request.form.get(key, 0)) for key in
                      ["previous_marks", "internal1", "internal2", "assignments", "project", "prelims"]}
            if any(v < 0 or v > 100 for v in values.values()):
                raise ValueError()
        except ValueError:
            flash("Enter valid marks between 0 and 100.")
            return redirect(url_for("marks", student_id=student_id))
        prediction = predict_student(values)
        existing = next((r for r in rows if r["student_id"] == student_id and r["subject"] == subject), None)
        target = existing if existing else dict.fromkeys(FIELDS, "")
        target.update({"student_id": student_id, "name": student["name"],
                       "class_name": student["class_name"], "subject": subject,
                       **{k: str(v) for k, v in values.items()},
                       "predicted_marks": str(prediction),
                       "performance": "Good" if prediction >= 75 else ("Average" if prediction >= 45 else "At Risk")})
        if not existing:
            rows.append(target)
        write_students(rows)
        flash("Marks saved and prediction generated.")
        return redirect(url_for("prediction", student_id=student_id))
    return render_template("marks.html", student=student)

@app.route("/prediction/<student_id>")
@login_required
def prediction(student_id):
    rows = [r for r in read_students() if r["student_id"] == student_id and r["subject"]]
    name = rows[0]["name"] if rows else student_id
    return render_template("prediction.html", rows=rows, name=name)

@app.route("/analysis")
@login_required
def analysis():
    rows = [r for r in read_students() if r["subject"]]
    counts = {"Good": 0, "Average": 0, "At Risk": 0}
    for r in rows:
        if r["performance"] in counts:
            counts[r["performance"]] += 1
    return render_template("analysis.html", counts=counts, total=len(rows))

@app.route("/reports")
@login_required
def reports():
    return render_template("reports.html")

@app.route("/reports/download")
@login_required
def download_report():
    rows = read_students()
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    mem = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    mem.seek(0)
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name="edupredict_report.csv")

if __name__ == "__main__":
    ensure_data()
    app.run(debug=True)
