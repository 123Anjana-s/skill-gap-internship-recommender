import math
import os
from functools import wraps
from urllib.parse import quote, urlencode

import mysql.connector
from dotenv import load_dotenv
from flask import (Flask, abort, flash, redirect, render_template,
                   request, session)
from werkzeug.security import check_password_hash, generate_password_hash

from matching import calculate_match, rank_internships

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-change-me")

from extras import register_extras
register_extras(app)
from resume_routes import register_resume
register_resume(app)
from roadmap_routes import register_roadmap
register_roadmap(app)

from chat_routes import register_chat
register_chat(app)

STATUSES = ["Applied", "Shortlisted", "Rejected", "Selected"]


# ---------- helpers ----------

def db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def safe_next(url, default="/internships"):
    """Only allow redirects to pages inside this site."""
    if url and url.startswith("/") and not url.startswith("//"):
        return url
    return default


def get_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    conn = db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT id, name, email, college, branch, year, preferred_location "
        "FROM users WHERE id = %s",
        (user_id,),
    )
    user = cur.fetchone()
    cur.close()
    conn.close()
    if not user:
        session.pop("user_id", None)
    return user


def current_skills():
    """Skills of the logged-in student, or the guest's picked skills."""
    user_id = session.get("user_id")
    if user_id:
        conn = db()
        cur = conn.cursor()
        cur.execute(
            "SELECT s.name FROM user_skills us "
            "JOIN skills s ON s.id = us.skill_id "
            "WHERE us.user_id = %s ORDER BY s.name",
            (user_id,),
        )
        names = [row[0] for row in cur.fetchall()]
        cur.close()
        conn.close()
        return names
    return session.get("skills", [])


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning")
            return redirect("/login?next=" + quote(request.path, safe=""))
        return view(*args, **kwargs)
    return wrapper


def profile_completion(user, skills):
    checks = [
        ("Name added", bool(user["name"])),
        ("College added", bool(user["college"])),
        ("Branch added", bool(user["branch"])),
        ("Year of study added", bool(user["year"])),
        ("Preferred location added", bool(user["preferred_location"])),
        ("At least 3 skills added", len(skills) >= 3),
    ]
    done = sum(1 for _, ok in checks if ok)
    return round(done / len(checks) * 100), checks


@app.context_processor
def inject_user():
    return {"current_user": get_user()}


# ---------- public pages ----------

@app.route("/")
def home():
    conn = db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS n FROM internships")
    total = cur.fetchone()["n"]
    cur.execute("SELECT COUNT(DISTINCT company) AS n FROM internships")
    companies = cur.fetchone()["n"]
    cur.execute("SELECT COUNT(*) AS n FROM skills")
    skill_count = cur.fetchone()["n"]

    cur.execute(
        """
        SELECT i.id, i.title, i.company, i.location, i.posted_at,
               GROUP_CONCAT(s.name SEPARATOR ',') AS skills
        FROM internships i
        LEFT JOIN internship_skills x ON x.internship_id = i.id
        LEFT JOIN skills s ON s.id = x.skill_id
        GROUP BY i.id
        ORDER BY i.posted_at DESC
        LIMIT 6
        """
    )
    latest = cur.fetchall()
    for job in latest:
        job["skill_list"] = job["skills"].split(",")[:4] if job["skills"] else []

    cur.close()
    conn.close()
    return render_template(
        "home.html", total=total, companies=companies,
        skill_count=skill_count, latest=latest,
    )


@app.route("/internships")
def internships():
    q = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    skill = request.args.get("skill", "").strip()
    sort = request.args.get("sort", "latest")
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except ValueError:
        page = 1
    per_page = 10

    def build_where(use_location):
        where, params = [], []
        if q:
            where.append(
                "(i.title LIKE %s OR i.company LIKE %s OR i.description LIKE %s "
                "OR EXISTS (SELECT 1 FROM internship_skills x3 "
                "JOIN skills s3 ON s3.id = x3.skill_id "
                "WHERE x3.internship_id = i.id AND s3.name LIKE %s))"
            )
            params += [f"%{q}%"] * 4
        if use_location and location:
            where.append("i.location LIKE %s")
            params.append(f"%{location}%")
        if skill:
            where.append(
                "EXISTS (SELECT 1 FROM internship_skills x2 "
                "JOIN skills s2 ON s2.id = x2.skill_id "
                "WHERE x2.internship_id = i.id AND s2.name = %s)"
            )
            params.append(skill)
        return ("WHERE " + " AND ".join(where)) if where else "", params

    conn = db()
    cur = conn.cursor(dictionary=True)

    where_sql, params = build_where(True)
    cur.execute(f"SELECT COUNT(*) AS n FROM internships i {where_sql}", params)
    total = cur.fetchone()["n"]

    # Nothing found in that location: show results from all locations instead.
    relaxed_from = None
    if total == 0 and location:
        where_sql, params = build_where(False)
        cur.execute(f"SELECT COUNT(*) AS n FROM internships i {where_sql}", params)
        total = cur.fetchone()["n"]
        if total > 0:
            relaxed_from = location

    order_sql = "i.title ASC" if sort == "title" else "i.posted_at DESC"
    total_pages = max(math.ceil(total / per_page), 1)
    page = min(page, total_pages)

    cur.execute(
        f"""
        SELECT i.id, i.title, i.company, i.location, i.posted_at, i.apply_url,
               GROUP_CONCAT(s.name SEPARATOR ',') AS skills
        FROM internships i
        LEFT JOIN internship_skills x ON x.internship_id = i.id
        LEFT JOIN skills s ON s.id = x.skill_id
        {where_sql}
        GROUP BY i.id
        ORDER BY {order_sql}
        LIMIT %s OFFSET %s
        """,
        params + [per_page, (page - 1) * per_page],
    )
    jobs = cur.fetchall()

    my_skill_list = current_skills()
    for job in jobs:
        job["skill_list"] = job["skills"].split(",") if job["skills"] else []
        if my_skill_list and job["skill_list"]:
            job["match"] = calculate_match(my_skill_list, job["skill_list"])["score"]
        else:
            job["match"] = None

    cur.execute("SELECT name FROM skills ORDER BY name")
    all_skills = [row["name"] for row in cur.fetchall()]

    cur.close()
    conn.close()

    qs = urlencode({k: v for k, v in
                    {"q": q, "location": location, "skill": skill, "sort": sort}.items() if v})
    pages = list(range(max(1, page - 2), min(total_pages, page + 2) + 1))

    return render_template(
        "browse.html", jobs=jobs, total=total, page=page,
        total_pages=total_pages, pages=pages, qs=qs, all_skills=all_skills,
        q=q, location=location, skill=skill, sort=sort,
        has_skills=bool(my_skill_list), relaxed_from=relaxed_from,
    )


@app.route("/internship/<int:internship_id>")
def internship_detail(internship_id):
    conn = db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT * FROM internships WHERE id = %s", (internship_id,))
    job = cur.fetchone()
    if not job:
        cur.close()
        conn.close()
        abort(404)

    cur.execute(
        """
        SELECT s.name FROM skills s
        JOIN internship_skills x ON x.skill_id = s.id
        WHERE x.internship_id = %s ORDER BY s.name
        """,
        (internship_id,),
    )
    skill_names = [row["name"] for row in cur.fetchall()]

    my_skill_list = current_skills()
    match = calculate_match(my_skill_list, skill_names) if my_skill_list else None

    resources = {}
    if match and match["missing"]:
        marks = ",".join(["%s"] * len(match["missing"]))
        cur.execute(
            f"""
            SELECT s.name, r.title, r.url
            FROM skill_resources r JOIN skills s ON s.id = r.skill_id
            WHERE s.name IN ({marks})
            """,
            match["missing"],
        )
        for row in cur.fetchall():
            resources.setdefault(row["name"], []).append(row)

    is_saved = False
    applied_status = None
    user_id = session.get("user_id")
    if user_id:
        cur.execute(
            "SELECT 1 AS x FROM saved_internships WHERE user_id = %s AND internship_id = %s",
            (user_id, internship_id),
        )
        is_saved = cur.fetchone() is not None
        cur.execute(
            "SELECT status FROM applications WHERE user_id = %s AND internship_id = %s",
            (user_id, internship_id),
        )
        app_row = cur.fetchone()
        applied_status = app_row["status"] if app_row else None

    cur.close()
    conn.close()
    return render_template(
        "detail.html", job=job, skill_names=skill_names, match=match,
        resources=resources, is_saved=is_saved, applied_status=applied_status,
    )


# ---------- guest skills (before login) ----------

@app.route("/my-skills", methods=["GET", "POST"])
def my_skills():
    if session.get("user_id"):
        return redirect("/profile")

    if request.method == "POST":
        session["skills"] = request.form.getlist("skills")
        return redirect(safe_next(request.form.get("next")))

    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT name FROM skills ORDER BY name")
    all_skills = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return render_template(
        "my_skills.html", all_skills=all_skills,
        selected=session.get("skills", []),
        next_url=safe_next(request.args.get("next")),
    )


# ---------- accounts ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        college = request.form.get("college", "").strip()
        branch = request.form.get("branch", "").strip()
        year = request.form.get("year") or None

        error = None
        if not name or not email or not password:
            error = "Name, email and password are required."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."

        if not error:
            conn = db()
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cur.fetchone():
                error = "An account with this email already exists."
            else:
                cur.execute(
                    "INSERT INTO users (name, email, password_hash, college, branch, year) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (name, email, generate_password_hash(password), college, branch, year),
                )
                user_id = cur.lastrowid
                for skill_name in session.get("skills", []):
                    cur.execute(
                        "INSERT IGNORE INTO user_skills (user_id, skill_id) "
                        "SELECT %s, id FROM skills WHERE name = %s",
                        (user_id, skill_name),
                    )
                conn.commit()
                cur.close()
                conn.close()
                session.pop("skills", None)
                session["user_id"] = user_id
                flash("Welcome! Complete your profile to get better matches.", "success")
                return redirect("/profile")
            cur.close()
            conn.close()

        flash(error, "danger")

    return render_template("register.html", form=request.form)


@app.route("/login", methods=["GET", "POST"])
def login():
    next_url = safe_next(request.values.get("next"), "/dashboard")
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, password_hash FROM users WHERE email = %s", (email,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if row and check_password_hash(row["password_hash"], password):
            session["user_id"] = row["id"]
            return redirect(next_url)
        flash("Incorrect email or password.", "danger")

    return render_template("login.html", next_url=next_url)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect("/")


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user_id = session["user_id"]
    conn = db()
    cur = conn.cursor()

    if request.method == "POST":
        cur.execute(
            "UPDATE users SET name = %s, college = %s, branch = %s, year = %s, "
            "preferred_location = %s WHERE id = %s",
            (
                request.form.get("name", "").strip(),
                request.form.get("college", "").strip(),
                request.form.get("branch", "").strip(),
                request.form.get("year") or None,
                request.form.get("preferred_location", "").strip(),
                user_id,
            ),
        )
        cur.execute("DELETE FROM user_skills WHERE user_id = %s", (user_id,))
        for skill_name in request.form.getlist("skills"):
            cur.execute(
                "INSERT IGNORE INTO user_skills (user_id, skill_id) "
                "SELECT %s, id FROM skills WHERE name = %s",
                (user_id, skill_name),
            )
        conn.commit()
        cur.close()
        conn.close()
        flash("Profile saved.", "success")
        return redirect("/profile")

    cur.execute("SELECT name FROM skills ORDER BY name")
    all_skills = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()

    selected = current_skills()
    user = get_user()
    percent, checks = profile_completion(user, selected)
    return render_template(
        "profile.html", user=user, all_skills=all_skills,
        selected=selected, percent=percent, checks=checks,
    )


# ---------- save, apply, track ----------

@app.route("/save/<int:internship_id>", methods=["POST"])
def toggle_save(internship_id):
    next_url = safe_next(request.form.get("next"), "/dashboard")
    user_id = session.get("user_id")
    if not user_id:
        flash("Please log in to save internships.", "warning")
        return redirect("/login?next=" + quote(next_url, safe=""))

    conn = db()
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM saved_internships WHERE user_id = %s AND internship_id = %s",
        (user_id, internship_id),
    )
    if cur.fetchone():
        cur.execute(
            "DELETE FROM saved_internships WHERE user_id = %s AND internship_id = %s",
            (user_id, internship_id),
        )
        flash("Removed from your saved internships.", "success")
    else:
        cur.execute(
            "INSERT INTO saved_internships (user_id, internship_id) VALUES (%s, %s)",
            (user_id, internship_id),
        )
        flash("Saved. Find it on your dashboard.", "success")
    conn.commit()
    cur.close()
    conn.close()
    return redirect(next_url)


@app.route("/apply/<int:internship_id>", methods=["POST"])
def apply(internship_id):
    conn = db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT apply_url FROM internships WHERE id = %s", (internship_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        abort(404)

    user_id = session.get("user_id")
    if user_id:
        cur.execute(
            "INSERT IGNORE INTO applications (user_id, internship_id) VALUES (%s, %s)",
            (user_id, internship_id),
        )
        conn.commit()
    cur.close()
    conn.close()

    url = row["apply_url"] or ""
    if url.startswith(("http://", "https://")):
        return redirect(url)
    return redirect(f"/internship/{internship_id}")


@app.route("/application/<int:application_id>/status", methods=["POST"])
@login_required
def update_status(application_id):
    status = request.form.get("status")
    if status in STATUSES:
        conn = db()
        cur = conn.cursor()
        cur.execute(
            "UPDATE applications SET status = %s WHERE id = %s AND user_id = %s",
            (status, application_id, session["user_id"]),
        )
        conn.commit()
        cur.close()
        conn.close()
    return redirect("/dashboard#applications")


@app.route("/dashboard")
@login_required
def dashboard():
    user = get_user()
    user_id = user["id"]
    skills = current_skills()
    percent, _ = profile_completion(user, skills)

    conn = db()
    recommended = rank_internships(conn, skills, limit=5) if skills else []

    cur = conn.cursor(dictionary=True)
    cur.execute(
        """
        SELECT i.id, i.title, i.company, i.location
        FROM saved_internships sv JOIN internships i ON i.id = sv.internship_id
        WHERE sv.user_id = %s ORDER BY i.id DESC
        """,
        (user_id,),
    )
    saved = cur.fetchall()

    cur.execute(
        """
        SELECT a.id, a.status, a.applied_at, i.id AS internship_id, i.title, i.company
        FROM applications a JOIN internships i ON i.id = a.internship_id
        WHERE a.user_id = %s ORDER BY a.applied_at DESC
        """,
        (user_id,),
    )
    applications = cur.fetchall()

    cur.execute(
        """
        SELECT s.name, COUNT(*) AS n
        FROM internship_skills x JOIN skills s ON s.id = x.skill_id
        GROUP BY s.id, s.name ORDER BY n DESC LIMIT 40
        """
    )
    demand = cur.fetchall()
    cur.close()
    conn.close()

    have = {s.lower() for s in skills}
    gap = [d for d in demand if d["name"].lower() not in have][:8]

    return render_template(
        "dashboard.html", user=user, skills=skills, percent=percent,
        recommended=recommended, saved=saved, applications=applications,
        statuses=STATUSES,
        gap_names=[g["name"] for g in gap],
        gap_counts=[g["n"] for g in gap],
    )


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")