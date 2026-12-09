import io
import re

from docx import Document
from pypdf import PdfReader

try:
    import spacy
    from spacy.matcher import PhraseMatcher
    NLP = spacy.blank("en")
except Exception:          # spaCy missing: use the simple matcher instead
    NLP = None

# Alternative spellings mapped to the skill name used in your database.
ALIASES = {
    "js": "JavaScript", "nodejs": "Node.js", "node js": "Node.js",
    "reactjs": "React", "react js": "React", "react.js": "React",
    "ml": "Machine Learning", "natural language processing": "NLP",
    "powerbi": "Power BI", "ms excel": "Excel", "microsoft excel": "Excel",
    "postgres": "PostgreSQL", "mongo": "MongoDB",
    "html5": "HTML", "css3": "CSS", "ui ux": "UI/UX",
    "sklearn": "Scikit-learn", "scikit learn": "Scikit-learn",
    "tensor flow": "TensorFlow", "cpp": "C++", "c plus plus": "C++",
    "google cloud": "GCP", "amazon web services": "AWS", "k8s": "Kubernetes",
    "data visualisation": "Data Visualization", "data viz": "Data Visualization",
    "rest apis": "REST API", "restful api": "REST API", "restful apis": "REST API",
    "team work": "Teamwork", "problem-solving": "Problem Solving",
}


def extract_text(file_storage):
    """Read the text of an uploaded PDF, DOCX or TXT file."""
    name = (file_storage.filename or "").lower()
    data = file_storage.read()

    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)

    if name.endswith(".docx"):
        document = Document(io.BytesIO(data))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    parts.append(cell.text)
        return "\n".join(parts)

    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")

    raise ValueError("Unsupported file type")


def find_skills(text, skill_names):
    """Return the skills (from skill_names) mentioned in the text."""
    wanted = {s.lower(): s for s in skill_names}

    terms = dict(wanted)                         # phrase -> skill name
    for alias, skill in ALIASES.items():
        if skill.lower() in wanted:
            terms[alias] = wanted[skill.lower()]

    text = re.sub(r"\s+", " ", text)[:200000]
    found = set()

    if NLP is not None:
        by_skill = {}
        for phrase, skill in terms.items():
            by_skill.setdefault(skill, []).append(NLP.make_doc(phrase))

        matcher = PhraseMatcher(NLP.vocab, attr="LOWER")
        for skill, docs in by_skill.items():
            matcher.add(skill, docs)

        for match_id, start, end in matcher(NLP.make_doc(text)):
            found.add(NLP.vocab.strings[match_id])
    else:
        lowered = text.lower()
        for phrase, skill in terms.items():
            pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
            if re.search(pattern, lowered):
                found.add(skill)

    return sorted(found)