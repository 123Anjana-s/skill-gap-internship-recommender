import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
)
print("Connected:", conn.is_connected())
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM skills")
print("Skills in DB:", cur.fetchone()[0])
conn.close()