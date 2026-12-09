from resume_nlp import NLP, find_skills

print("spaCy active:", NLP is not None)

text = """
Skills: Python, SQL, MS Excel, ReactJS, Power BI, machine learning,
Problem-solving, Node JS. Built a REST APIs project using Flask.
"""
skills = ["Python", "SQL", "Excel", "React", "Power BI", "Machine Learning",
          "Problem Solving", "Node.js", "REST API", "Flask", "Java", "JavaScript"]

print(find_skills(text, skills))