import os, requests
from dotenv import load_dotenv

load_dotenv()
url = "https://api.adzuna.com/v1/api/jobs/in/search/1"
params = {
    "app_id": os.getenv("ADZUNA_APP_ID"),
    "app_key": os.getenv("ADZUNA_APP_KEY"),
    "what": "internship",
    "results_per_page": 5,
}
r = requests.get(url, params=params)
print("Status:", r.status_code)
data = r.json()
for job in data.get("results", []):
    print(job["title"], "|", job["company"]["display_name"])