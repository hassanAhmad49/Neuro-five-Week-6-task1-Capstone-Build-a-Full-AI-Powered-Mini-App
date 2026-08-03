"""
routes/report_routes.py

Report page rendering and JSON download endpoint. PDF download is
handled client-side via the browser's print dialog (window.print) on
the report page to avoid adding a heavyweight server-side PDF renderer.
"""

import json

from flask import Blueprint, render_template, Response, abort

from models.database_models import db, AnalysisHistory
from services.report_service import build_json_export, build_report_context

report_bp = Blueprint("report", __name__)


def _load_history_or_404(analysis_id: str) -> AnalysisHistory:
    record = db.session.get(AnalysisHistory, analysis_id)
    if record is None:
        abort(404)
    return record


@report_bp.route("/report/<analysis_id>")
def report(analysis_id):
    record = _load_history_or_404(analysis_id)
    analysis_dict = json.loads(record.result_json)
    context = build_report_context(analysis_dict, record.target_job_title, record.resume_filename)
    return render_template("report.html", **context, record=record.to_dict())


@report_bp.route("/report/<analysis_id>/download/json")
def download_json(analysis_id):
    record = _load_history_or_404(analysis_id)
    analysis_dict = json.loads(record.result_json)
    export_str = build_json_export(analysis_dict, record.target_job_title, record.resume_filename)

    return Response(
        export_str,
        mimetype="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=resume_analysis_{analysis_id[:8]}.json"
        },
    )
