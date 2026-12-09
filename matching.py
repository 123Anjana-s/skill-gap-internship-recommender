MIN_SKILLS = 3   # an internship is treated as needing at least 3 skills

# (skill you have, skill the job asks for): credit from 0 to 1.
# These weights are judgement calls. Change them to suit your project.
IMPLIES = {
    ("MySQL", "SQL"): 0.9, ("PostgreSQL", "SQL"): 0.9, ("Oracle", "SQL"): 0.8,
    ("React", "JavaScript"): 0.8, ("Node.js", "JavaScript"): 0.8,
    ("Angular", "TypeScript"): 0.6, ("TypeScript", "JavaScript"): 0.9,
    ("Flask", "Python"): 0.7, ("Django", "Python"): 0.7,
    ("Pandas", "Python"): 0.7, ("NumPy", "Python"): 0.7,
    ("Spring Boot", "Java"): 0.7,
    ("Bootstrap", "CSS"): 0.7, ("Tailwind", "CSS"): 0.7,
    ("Scikit-learn", "Machine Learning"): 0.7,
    ("Deep Learning", "Machine Learning"): 0.8,
    ("TensorFlow", "Deep Learning"): 0.7, ("PyTorch", "Deep Learning"): 0.7,
    ("Power BI", "Data Visualization"): 0.7, ("Tableau", "Data Visualization"): 0.7,
    ("Ethical Hacking", "Cybersecurity"): 0.7,
    ("SEO", "Digital Marketing"): 0.6, ("Content Marketing", "Digital Marketing"): 0.6,
    ("Kubernetes", "Docker"): 0.6,
    ("AWS", "Cloud"): 0.8, ("Azure", "Cloud"): 0.8, ("GCP", "Cloud"): 0.8,
}

# (skill, skill, credit): related in both directions.
PEERS = [
    ("MySQL", "PostgreSQL", 0.6), ("MySQL", "Oracle", 0.5), ("PostgreSQL", "Oracle", 0.5),
    ("AWS", "Azure", 0.6), ("AWS", "GCP", 0.6), ("Azure", "GCP", 0.6),
    ("Power BI", "Tableau", 0.7), ("TensorFlow", "PyTorch", 0.7),
    ("JavaScript", "TypeScript", 0.8), ("Java", "Kotlin", 0.5),
    ("Photoshop", "Illustrator", 0.5), ("Figma", "UI/UX", 0.5),
]

CREDIT = {}
for (have, need), credit in IMPLIES.items():
    CREDIT[(have.lower(), need.lower())] = credit
for a, b, credit in PEERS:
    for pair in ((a.lower(), b.lower()), (b.lower(), a.lower())):
        CREDIT[pair] = max(credit, CREDIT.get(pair, 0))


def calculate_match(user_skills, job_skills):
    """Compare a student's skills with an internship's skills."""
    user = {s.lower() for s in user_skills}
    matched, missing, partial = [], [], {}
    points = 0.0

    for skill in sorted(job_skills):
        if skill.lower() in user:
            matched.append(skill)
            points += 1
            continue

        missing.append(skill)
        best_name, best_credit = None, 0.0
        for have in user_skills:
            credit = CREDIT.get((have.lower(), skill.lower()), 0)
            if credit > best_credit:
                best_name, best_credit = have, credit
        if best_name:
            partial[skill] = {"have": best_name, "credit": best_credit}
            points += best_credit

    # Using at least MIN_SKILLS as the denominator stops internships with
    # only one tagged skill from scoring 100%.
    denominator = max(len(job_skills), MIN_SKILLS)
    score = round(points / denominator * 100) if job_skills else 0

    return {
        "score": min(score, 100),
        "matched": matched,
        "missing": missing,
        "partial": partial,
        "has_skills": bool(job_skills),
    }


def rank_internships(conn, user_skills, limit=10):
    """Return the best-matching internships for a list of skills."""
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """
        SELECT i.id, i.title, i.company, i.location, i.apply_url,
               GROUP_CONCAT(s.name SEPARATOR ',') AS skills
        FROM internships i
        JOIN internship_skills x ON x.internship_id = i.id
        JOIN skills s ON s.id = x.skill_id
        GROUP BY i.id
        """
    )

    results = []
    seen = set()
    for row in cur.fetchall():
        key = (row["title"], row["company"], row["location"])
        if key in seen:               # skip duplicate listings
            continue
        seen.add(key)

        job_skills = row["skills"].split(",")
        result = calculate_match(user_skills, job_skills)
        if result["matched"] or result["partial"]:
            row.update(result)
            results.append(row)
    cur.close()

    # Best score first; on a tie, the internship matching more skills wins.
    results.sort(key=lambda r: (r["score"], len(r["matched"])), reverse=True)
    return results[:limit]