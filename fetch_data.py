import os
import re
import sys
from datetime import date, datetime

import mysql.connector
import requests
from dotenv import load_dotenv

load_dotenv()

COUNTRY = "in"
QUERIES = ["internship", "intern", "trainee"]
CITIES = ["Pune", "Mumbai", "Bangalore", "Hyderabad", "Delhi", "Chennai", "Kolkata", "Ahmedabad"]
PAGES = 2                           # pages per search
RESULTS_PER_PAGE = 50


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def fetch_jobs(query, page, where=None):
    url = f"https://api.adzuna.com/v1/api/jobs/{COUNTRY}/search/{page}"
    params = {
        "app_id": os.getenv("ADZUNA_APP_ID"),
        "app_key": os.getenv("ADZUNA_APP_KEY"),
        "what": query,
        "results_per_page": RESULTS_PER_PAGE,
    }
    if where:
        params["where"] = where
    r = requests.get(url, params=params, timeout=30)
    if r.status_code != 200:
        print(f"  API error {r.status_code} for '{query}' page {page}")
        return []
    return r.json().get("results", [])


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        return None


def find_skills(text, skills):
    """Return the ids of skills mentioned in the text."""
    found = []
    for name, skill_id in skills.items():
        pattern = r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])"
        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill_id)
    return found


def build_searches():
    """A city named on the command line, or the base searches plus today's city."""
    if len(sys.argv) > 1:
        city = " ".join(sys.argv[1:])
        return [("internship", city), ("intern", city)]
    todays_city = CITIES[date.today().toordinal() % len(CITIES)]
    searches = [(query, None) for query in QUERIES]
    searches.append(("internship", todays_city))
    return searches


def main():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT name, id FROM skills")
    skills = dict(cur.fetchall())
    print(f"Loaded {len(skills)} skills")

    saved = 0
    tagged = 0

    for query, where in build_searches():
        for page in range(1, PAGES + 1):
            label = f"'{query}'" + (f" in {where}" if where else "")
            print(f"Fetching {label} page {page}...")
            for job in fetch_jobs(query, page, where):
                external_id = str(job.get("id"))
                title = job.get("title", "")
                company = (job.get("company") or {}).get("display_name", "")
                location = (job.get("location") or {}).get("display_name", "")
                description = job.get("description", "")
                apply_url = job.get("redirect_url", "")
                posted_at = parse_date(job.get("created"))

                cur.execute(
                    """
                    INSERT INTO internships
                      (external_id, title, company, location, description, apply_url, posted_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                      title = VALUES(title),
                      company = VALUES(company),
                      location = VALUES(location),
                      description = VALUES(description),
                      apply_url = VALUES(apply_url),
                      posted_at = VALUES(posted_at)
                    """,
                    (external_id, title, company, location, description, apply_url, posted_at),
                )
                saved += 1

                cur.execute("SELECT id FROM internships WHERE external_id = %s", (external_id,))
                internship_id = cur.fetchone()[0]

                for skill_id in find_skills(f"{title} {description}", skills):
                    cur.execute(
                        "INSERT IGNORE INTO internship_skills (internship_id, skill_id) VALUES (%s, %s)",
                        (internship_id, skill_id),
                    )
                    tagged += cur.rowcount

            conn.commit()

    cur.close()
    conn.close()
    print(f"Done. Processed {saved} listings, added {tagged} new skill tags.")


if __name__ == "__main__":
    main()