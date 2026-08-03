"""
routes/history_routes.py

Local analysis history: listing, searching/filtering, viewing, deleting,
and clearing history records stored in SQLite.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from extensions import limiter
from models.database_models import db, AnalysisHistory

history_bp = Blueprint("history", __name__)


@history_bp.route("/history")
def history():
    search_query = request.args.get("q", "").strip()
    job_title_filter = request.args.get("job_title", "").strip()

    query = AnalysisHistory.query

    if search_query:
        like_pattern = f"%{search_query}%"
        query = query.filter(
            db.or_(
                AnalysisHistory.resume_filename.ilike(like_pattern),
                AnalysisHistory.target_job_title.ilike(like_pattern),
            )
        )

    if job_title_filter:
        query = query.filter(AnalysisHistory.target_job_title == job_title_filter)

    records = query.order_by(AnalysisHistory.created_at.desc()).all()

    all_job_titles = sorted({r.target_job_title for r in AnalysisHistory.query.all()})

    return render_template(
        "history.html",
        records=[r.to_dict() for r in records],
        all_job_titles=all_job_titles,
        search_query=search_query,
        job_title_filter=job_title_filter,
    )


@history_bp.route("/history/<analysis_id>/delete", methods=["POST"])
def delete_history(analysis_id):
    record = db.session.get(AnalysisHistory, analysis_id)
    if record:
        db.session.delete(record)
        db.session.commit()
        flash("Analysis deleted from history.", "success")
    else:
        flash("Analysis record not found.", "warning")
    return redirect(url_for("history.history"))


@history_bp.route("/history/clear", methods=["POST"])
def clear_history():
    AnalysisHistory.query.delete()
    db.session.commit()
    flash("All analysis history has been cleared.", "success")
    return redirect(url_for("history.history"))
