from flask import render_template

FAQS = [
    (
        "How is my match score calculated?",
        "We compare the skills on your profile with the skills detected in each internship. "
        "The score is the share of the internship's skills that you already have. "
        "Green skills are ones you have and red skills are the gap.",
    ),
    (
        "Where do the internships come from?",
        "Listings are collected from the Adzuna job search service and refreshed regularly. "
        "When you click Apply you are taken to the original listing on the employer's or job board's page.",
    ),
    (
        "Why do some internships show no skills?",
        "Skills are detected from the listing's title and short description. "
        "If the description is brief or does not name specific skills, we cannot score it.",
    ),
    (
        "How do I get better matches?",
        "Complete your profile and add every skill you genuinely have. "
        "A profile with at least 3 skills gives the most useful recommendations.",
    ),
    (
        "Does clicking Apply submit my application?",
        "No. Apply opens the company's listing so you can apply there. "
        "We record it in your dashboard so you can track the status yourself.",
    ),
    (
        "Is my password safe?",
        "Passwords are stored in a scrambled (hashed) form, never as plain text.",
    ),
]


def register_extras(app):
    @app.route("/help")
    def help_page():
        return render_template("help.html", faqs=FAQS)

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "error.html", code=404, title="Page not found",
            message="The page you are looking for does not exist or has moved.",
        ), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template(
            "error.html", code=500, title="Something went wrong",
            message="We hit a problem on our side. Please try again in a moment.",
        ), 500