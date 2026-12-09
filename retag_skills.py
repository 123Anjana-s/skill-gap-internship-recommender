from fetch_data import get_connection, find_skills

conn = get_connection()
cur = conn.cursor()

cur.execute("SELECT name, id FROM skills")
skills = dict(cur.fetchall())

cur.execute("SELECT id, title, description FROM internships")
rows = cur.fetchall()

cur.execute("DELETE FROM internship_skills WHERE source = 'keyword'")

count = 0
for internship_id, title, description in rows:
    text = f"{title} {description or ''}"
    for skill_id in find_skills(text, skills):
        cur.execute(
            "INSERT IGNORE INTO internship_skills (internship_id, skill_id) VALUES (%s, %s)",
            (internship_id, skill_id),
        )
        count += 1

conn.commit()
cur.close()
conn.close()
print(f"Re-tagged {len(rows)} internships with {len(skills)} skills, {count} tags saved.")