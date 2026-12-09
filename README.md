# SkillBridge: AI-Powered Career Guidance Platform

Student skill-gap and internship recommendation system. Students add their skills
(by hand or from a resume), see a match score for every internship, find out which
skills they are missing, follow an AI-generated learning roadmap, and track their
applications.

## Features
- Internship search with keyword, location and skill filters, and pagination
- Match score with matched and missing skills, including partial credit for related skills
- Free learning links for missing skills
- Student accounts with profile and profile-completion bar
- Resume upload (PDF, DOCX, TXT) with NLP skill extraction
- AI skill extraction for internships with short descriptions (Gemini)
- AI career roadmap: personalised 4-week plan for a target role
- AI career chat assistant
- Saved internships, application tracker and dashboard with a skill-gap chart
- Daily data refresh from the Adzuna API
- Help/FAQ page and friendly error pages

## Tech stack
Python, Flask, MySQL (MySQL Workbench), Bootstrap 5, Chart.js, spaCy, pypdf, python-docx,
Adzuna API (internship data), Google Gemini API (AI features)

## How it works
Adzuna API -> fetch_data.py -> MySQL -> Flask -> web pages
Gemini API is used for AI skill extraction, the roadmap and the chat.
Resume text is processed locally and the file is not stored.

## How to run
1. Install Python 3.10+ and MySQL
2. `pip install -r requirements.txt`
3. Create the database in MySQL Workbench using `database/schema.sql`
4. Create a `.env` file:
   ```
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=internship_db
   ADZUNA_APP_ID=your_id
   ADZUNA_APP_KEY=your_key
   GEMINI_API_KEY=your_key
   GEMINI_MODEL=model_name
   SECRET_KEY=a_long_random_text
   FLASK_DEBUG=1
   ```
5. Load internships: `python fetch_data.py`
6. Start the site: `python app.py` and open http://127.0.0.1:5000

## Screenshots
![Home]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\HOME.png")
![Browse]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\BROWSE.png")
![Detail]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\DETAIL_profile.png")
![Dashboard]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\DASHBOARD.png")
![Roadmap]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\ROADMAP.png")
![Chat]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\CHAT.png")

![RESUME]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\RESUME.png")
![HELP]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\HELP.png")
![PHONE-SIZE_VIEW]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\PHONE-VIEW.png")
![WORKBENCH]("C:\Users\sarka\OneDrive\Desktop\career platform\screenshots\WORKBENCH.png")

## Security notes
Passwords are hashed. Private pages require login and each student only sees their own data.
Only skill names and the question text are sent to the AI, never names or emails.
The `.env` file is excluded from version control.

## Limitations
- One internship data source with short descriptions
- Free AI tier has low rate limits; AI answers can be wrong
- Related-skill weights are rule-based judgement calls
- No email verification, password reset or CSRF protection

## Future work
Learned skill-similarity, more data sources, email notifications, admin panel, deployment.
