"""
routes/main_routes.py

Landing page, analyzer entry page, and the static testing page.
"""

from flask import Blueprint, render_template
from config import Config
from services import llm_service

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/analyzer")
def analyzer():
    return render_template("analyzer.html")


@main_bp.route("/testing")
def testing():
    test_scenarios = [
        {
            "id": 1,
            "role": "Machine Learning Engineer",
            "job_description": (
                "We are looking for a Machine Learning Engineer with experience in Python, "
                "TensorFlow, deep learning, computer vision, REST APIs, cloud deployment, "
                "Docker, and MLOps."
            ),
            "resume_snippet": (
                "Experienced Python developer with 3 years building data pipelines and "
                "prototyping deep learning models using TensorFlow and PyTorch. Deployed "
                "models via REST APIs on AWS with Docker."
            ),
        },
        {
            "id": 2,
            "role": "Python Developer",
            "job_description": (
                "Seeking a Python Developer skilled in Flask or Django, REST API design, "
                "SQL databases, unit testing, and Git version control."
            ),
            "resume_snippet": (
                "Backend developer with experience building Flask REST APIs, writing unit "
                "tests with pytest, and working with PostgreSQL databases."
            ),
        },
        {
            "id": 3,
            "role": "Data Analyst",
            "job_description": (
                "Data Analyst role requiring SQL, Excel, data visualization tools like "
                "Tableau or Power BI, and strong statistical analysis skills."
            ),
            "resume_snippet": (
                "Analyst with 2 years of experience writing complex SQL queries, building "
                "dashboards in Power BI, and presenting insights to stakeholders."
            ),
        },
        {
            "id": 4,
            "role": "Frontend Web Developer",
            "job_description": (
                "Frontend Developer needed with strong HTML, CSS, JavaScript, React, and "
                "responsive design experience."
            ),
            "resume_snippet": (
                "Frontend developer skilled in building responsive interfaces with HTML, "
                "CSS, JavaScript, and React, including component-based architecture."
            ),
        },
        {
            "id": 5,
            "role": "Software Engineer",
            "job_description": (
                "Software Engineer with experience in object-oriented design, data "
                "structures, algorithms, and collaborative Agile development."
            ),
            "resume_snippet": (
                "Software engineer with a Computer Science background, experienced in "
                "object-oriented programming, algorithm design, and Agile team workflows."
            ),
        },
    ]
    return render_template(
        "testing.html",
        test_scenarios=test_scenarios,
        demo_mode=Config.DEMO_MODE,
        llm_configured=llm_service.is_configured(),
        llm_provider=Config.LLM_PROVIDER,
    )
