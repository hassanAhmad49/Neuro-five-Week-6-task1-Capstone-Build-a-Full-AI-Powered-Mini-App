"""
models/database_models.py

SQLAlchemy database models. Used to store lightweight analysis history.
By default the full resume text is NOT stored, only metadata and results,
in line with the application's privacy-by-default policy.
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class AnalysisHistory(db.Model):
    __tablename__ = "analysis_history"

    id = db.Column(db.String(36), primary_key=True)  # UUID
    resume_filename = db.Column(db.String(255), nullable=False)
    target_job_title = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    overall_resume_score = db.Column(db.Integer, nullable=False)
    job_match_score = db.Column(db.Integer, nullable=False)

    final_assessment = db.Column(db.Text, nullable=True)

    # Full structured JSON result (safe to keep - does not include raw
    # resume text, only the AI's derived analysis).
    result_json = db.Column(db.Text, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "resume_filename": self.resume_filename,
            "target_job_title": self.target_job_title,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "overall_resume_score": self.overall_resume_score,
            "job_match_score": self.job_match_score,
            "final_assessment": self.final_assessment,
        }
