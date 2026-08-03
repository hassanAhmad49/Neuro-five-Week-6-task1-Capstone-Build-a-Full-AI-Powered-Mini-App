"""
tests/test_routes.py

Integration tests for core Flask routes using the test client.
"""

import os
import sys
import io
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from models.database_models import db


@pytest.fixture
def client(tmp_path, monkeypatch):
    from config import Config

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path}/test.db")
    monkeypatch.setattr(Config, "UPLOAD_FOLDER", str(tmp_path))
    monkeypatch.setattr(Config, "WTF_CSRF_ENABLED", False, raising=False)

    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False

    with app.test_client() as test_client:
        with app.app_context():
            db.create_all()
        yield test_client


def test_landing_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"AI Career Assistant" in response.data


def test_analyzer_page_loads(client):
    response = client.get("/analyzer")
    assert response.status_code == 200
    assert b"Analyzer" in response.data or b"resume" in response.data.lower()


def test_testing_page_loads(client):
    response = client.get("/testing")
    assert response.status_code == 200


def test_history_page_loads_empty(client):
    response = client.get("/history")
    assert response.status_code == 200
    assert b"No analysis history yet" in response.data


def test_404_for_unknown_analysis(client):
    response = client.get("/results/does-not-exist")
    assert response.status_code == 404


def test_analyze_rejects_missing_file(client):
    response = client.post(
        "/analyze",
        data={"target_job_title": "Python Developer", "job_description": "x" * 40},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400
    json_data = response.get_json()
    assert json_data["success"] is False
    assert json_data["stage"] == "file_validation"


def test_analyze_rejects_non_pdf_file(client):
    data = {
        "target_job_title": "Python Developer",
        "job_description": "x" * 40,
        "resume": (io.BytesIO(b"not a real pdf"), "resume.txt"),
    }
    response = client.post("/analyze", data=data, content_type="multipart/form-data")
    assert response.status_code == 400


def test_analyze_rejects_short_job_description(client):
    data = {
        "target_job_title": "Python Developer",
        "job_description": "too short",
        "resume": (io.BytesIO(b"%PDF-1.4 fake"), "resume.pdf"),
    }
    response = client.post("/analyze", data=data, content_type="multipart/form-data")
    assert response.status_code == 400
    json_data = response.get_json()
    assert json_data["stage"] == "input_validation"
