from flask import Flask, render_template, request, redirect, url_for, flash
import psycopg2
import psycopg2.extras
from flask_bcrypt import Bcrypt

# ================= CONFIGURATION =================
DB_HOST = "localhost"
DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASSWORD = "3095"

SECRET_KEY = "candidate_shortlisting_secret_key"

# ================= APP SETUP =================
app = Flask(__name__)
app.secret_key = SECRET_KEY
bcrypt = Bcrypt(app)

# ================= DATABASE CONNECTION =================
def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

# ================= MATCH LOGIC =================
def calculate_match(candidate_skills, job_skills):
    candidate_set = set(skill.strip().lower() for skill in candidate_skills.split(","))
    job_set = set(skill.strip().lower() for skill in job_skills.split(","))

    if len(job_set) == 0:
        return 0

    matched = candidate_set.intersection(job_set)
    return (len(matched) / len(job_set)) * 100

# ================= HOME =================
@app.route("/")
def home():
    return render_template("index.html")

# ================= REGISTER =================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        skills = request.form["skills"]
        experience = int(request.form["experience"])

        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO candidates (name, email, password, skills, experience, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (name, email, hashed_password, skills, experience, "Pending"))

        conn.commit()
        cur.close()
        conn.close()

        flash("Registration successful!")
        return redirect(url_for("login"))

    return render_template("register.html")

# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        cur.execute("SELECT * FROM candidates WHERE email = %s", (email,))
        user = cur.fetchone()

        cur.close()
        conn.close()

        if user and bcrypt.check_password_hash(user["password"], password):
            return redirect(url_for("jobs"))
        else:
            flash("Invalid email or password")

    return render_template("login.html")

# ================= JOBS =================
@app.route("/jobs")
def jobs():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("SELECT * FROM jobs")
    jobs = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("jobs.html", jobs=jobs)

# ================= APPLY =================
@app.route("/apply/<int:job_id>/<int:candidate_id>")
def apply(job_id, candidate_id):

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("SELECT skills FROM candidates WHERE id=%s", (candidate_id,))
    candidate = cur.fetchone()

    cur.execute("SELECT required_skills FROM jobs WHERE id=%s", (job_id,))
    job = cur.fetchone()

    if not candidate or not job:
        return "Invalid data"

    match = calculate_match(candidate["skills"], job["required_skills"])
    status = "Shortlisted" if match >= 60 else "Rejected"

    cur.execute("UPDATE candidates SET status=%s WHERE id=%s",
                (status, candidate_id))

    conn.commit()
    cur.close()
    conn.close()

    flash(f"Application submitted! Match: {round(match,2)}%")
    return redirect(url_for("jobs"))

# ================= ADMIN DASHBOARD =================
@app.route("/admin")
def admin_dashboard():

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("SELECT * FROM candidates")
    candidates = cur.fetchall()

    cur.execute("SELECT * FROM jobs")
    jobs = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("dashboard.html",
                           candidates=candidates,
                           jobs=jobs)

# ================= UPDATE STATUS =================
@app.route("/update_status/<int:candidate_id>/<status>")
def update_status(candidate_id, status):

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("UPDATE candidates SET status=%s WHERE id=%s",
                (status, candidate_id))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for("admin_dashboard"))

# ================= ADD JOB =================
@app.route("/add_job", methods=["POST"])
def add_job():

    title = request.form["title"]
    skills = request.form["skills"]
    experience = request.form["experience"]

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO jobs (title, required_skills, min_experience)
        VALUES (%s, %s, %s)
    """, (title, skills, experience))

    conn.commit()
    cur.close()
    conn.close()

    flash("Job added successfully!")
    return redirect(url_for("admin_dashboard"))

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
