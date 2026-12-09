from fetch_data import get_connection
from matching import rank_internships

conn = get_connection()
my_skills = ["Python", "SQL", "Excel"]

for r in rank_internships(conn, my_skills, limit=5):
    print(f"{r['score']}% | {r['title']} | {r['company']}")
    print("   matched:", r["matched"])
    print("   missing:", r["missing"])

conn.close()