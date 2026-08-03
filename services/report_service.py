"""
services/report_service.py

Prepares downloadable report data (JSON export) and report metadata.
The Report page itself uses the browser's print-to-PDF functionality
for a "Download report as PDF" experience without adding a heavy
server-side PDF rendering dependency.
"""

import json
from datetime import datetime


def build_json_export(analysis_dict: dict, target_job_title: str, resume_filename: str) -> str:
    """
    Builds a pretty-printed JSON string suitable for download, including
    light metadata alongside the AI analysis result.
    """
    export_payload = {
        "meta": {
            "application": "AI Career Assistant",
            "generated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
            "target_job_title": target_job_title,
            "resume_filename": resume_filename,
            "disclaimer": (
                "This analysis is AI-generated guidance based only on the uploaded resume and "
                "job description. It does not guarantee employment or interview outcomes."
            ),
        },
        "analysis": analysis_dict,
    }
    return json.dumps(export_payload, indent=2)


def build_report_context(analysis_dict: dict, target_job_title: str, resume_filename: str) -> dict:
    return {
        "generated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "target_job_title": target_job_title,
        "resume_filename": resume_filename,
        "analysis": analysis_dict,
    }
