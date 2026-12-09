import os
from functools import wraps
from urllib.parse import quote

import mysql.connector
from flask import flash, redirect, render_template, request, session

from resume_nlp import extract_text, find_skills

ALLOWED = (".pdf", ".docx", ".txt")


def _db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def register_resume(app):
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024    # 5 MB upload limit

    def need_login(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not session.get("user_id"):
                flash("Please log in to upload your resume.", "warning")
                return redirect("/login?next=" + quote("/resume", safe=""))
            return view(*args, **kwargs)
        return wrapper

    @app.errorhandler(413)
    def too_large(error):
        flash("That file is too large. Please upload a file under 5 MB.", "danger")
        return redirect("/resume")

    @app.route("/resume", methods=["GET", "POST"])
    @need_login
    def resume():
        if request.method == "GET":
            return render_template("resume.html", stage="upload")

        file = request.files.get("resume")
        if not file or not file.filename:
            flash("Please choose a file first.", "danger")
            return redirect("/resume")
        if not file.filename.lower().endswith(ALLOWED):
            flash("Please upload a PDF, DOCX or TXT file.", "danger")
            return redirect("/resume")

        try:
            text = extract_text(file)
        except Exception:
            flash("We could not read that file. Try another copy or format.", "danger")
            return redirect("/resume")

        if len(text.strip()) < 30:
            flash("We could not find readable text. Scanned-image resumes are "
                  "not supported. Use a text-based PDF or a DOCX file.", "danger")
            return redirect("/resume")

        conn = _db()
        cur = conn.cursor()
        cur.execute("SELECT name FROM skills ORDER BY name")
        all_skills = [row[0] for row in cur.fetchall()]
        cur.execute(
            "SELECT s.name FROM user_skills us JOIN skills s ON s.id = us.skill_id "
            "WHERE us.user_id = %s",
            (session["user_id"],),
        )
        have = {row[0] for row in cur.fetchall()}
        cur.close()
        conn.close()

        found = find_skills(text, all_skills)
        return render_template(
            "resume.html", stage="review", filename=file.filename,
            new=[s for s in found if s not in have],
            already=[s for s in found if s in have],
        )

    @app.route("/resume/confirm", methods=["POST"])
    @need_login
    def resume_confirm():
        chosen = request.form.getlist("skills")
        conn = _db()
        cur = conn.cursor()
        added = 0
        for name in chosen:
            cur.execute(
                "INSERT IGNORE INTO user_skills (user_id, skill_id) "
                "SELECT %s, id FROM skills WHERE name = %s",
                (session["user_id"], name),
            )
            added += cur.rowcount
        conn.commit()
        cur.close()
        conn.close()
        flash(f"{added} skill{'s' if added != 1 else ''} added to your profile.", "success")
        return redirect("/profile")