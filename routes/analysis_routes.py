"""
routes/analysis_routes.py

Handles the core analysis pipeline: receiving the uploaded resume and
form data, extracting text, calling the AI, validating output, storing
a lightweight history record, and serving the results / processing /
comparison pages.
"""

import json

from flask import Blueprint, render_template, request, jsonify, abort, current_app

from extensions import limiter
from config import Config
from models.database_models import db, AnalysisHistory
from services.pdf_service import extract_text_from_pdf, PDFExtractionError
from services.validation_service import (
    validate_job_title,
    validate_job_description,
    InputValidationError,
)
from services.analysis_service import run_analysis, AnalysisPipelineError
from utils.file_validator import (
    validate_upload,
    build_safe_filepath,
    delete_file_safely,
    FileValidationError,
)
from utils.helpers import generate_analysis_id
from utils.logger import safe_preview

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/processing")
def processing():
    return render_template("processing.html")


@analysis_bp.route("/analyze", methods=["POST"])
@limiter.limit(Config.RATE_LIMIT_ANALYZE)
def analyze():
    """
    AJAX endpoint that runs the full pipeline and returns JSON:
    { "success": true, "redirect_url": "/results/<id>" }
    or
    { "success": false, "stage": "...", "error": "..." }
    """
    logger = current_app.logger
    temp_filepath = None

    try:
        # ---- 1. Validate form fields ----
        try:
            target_job_title = validate_job_title(request.form.get("target_job_title", ""))
            job_description = validate_job_description(request.form.get("job_description", ""))
        except InputValidationError as exc:
            return jsonify({"success": False, "stage": "input_validation", "error": str(exc)}), 400

        # ---- 2. Validate uploaded file ----
        resume_file = request.files.get("resume")
        try:
            validate_upload(resume_file)
        except FileValidationError as exc:
            return jsonify({"success": False, "stage": "file_validation", "error": str(exc)}), 400

        original_filename = resume_file.filename

        # ---- 3. Save securely to a temporary path ----
        try:
            temp_filepath = build_safe_filepath(Config.UPLOAD_FOLDER, original_filename)
            resume_file.save(temp_filepath)
        except FileValidationError as exc:
            return jsonify({"success": False, "stage": "file_validation", "error": str(exc)}), 400

        logger.info(f"Resume received: filename_preview={safe_preview(original_filename, 40)}")

        # ---- 4. Extract text ----
        try:
            resume_text = extract_text_from_pdf(temp_filepath)
        except PDFExtractionError as exc:
            return jsonify({"success": False, "stage": "pdf_extraction", "error": str(exc)}), 422

        # ---- 5. Run AI analysis pipeline ----
        try:
            result = run_analysis(target_job_title, job_description, resume_text, logger=logger)
        except AnalysisPipelineError as exc:
            return jsonify({"success": False, "stage": exc.stage, "error": str(exc)}), 502

        analysis = result["analysis"]
        raw_json = result["raw_json"]

        # ---- 6. Persist lightweight history record (no raw resume text stored) ----
        analysis_id = generate_analysis_id()
        history_record = AnalysisHistory(
            id=analysis_id,
            resume_filename=original_filename,
            target_job_title=target_job_title,
            overall_resume_score=analysis.overall_resume_score,
            job_match_score=analysis.job_match_score,
            final_assessment=analysis.final_assessment,
            result_json=json.dumps(raw_json),
        )
        db.session.add(history_record)
        db.session.commit()

        logger.info(
            f"Analysis complete: id={analysis_id} score={analysis.overall_resume_score} "
            f"match={analysis.job_match_score} demo_mode={result['used_demo_mode']}"
        )

        return jsonify(
            {
                "success": True,
                "redirect_url": f"/results/{analysis_id}",
                "used_demo_mode": result["used_demo_mode"],
            }
        )

    except Exception as exc:  # noqa: BLE001 - final safety net, never leak internals
        logger.error(f"Unexpected error in /analyze: {type(exc).__name__}")
        return (
            jsonify(
                {
                    "success": False,
                    "stage": "unknown",
                    "error": "An unexpected error occurred while analyzing your resume. Please try again.",
                }
            ),
            500,
        )
    finally:
        # ---- 7. Always delete the temporary uploaded file ----
        delete_file_safely(temp_filepath)


@analysis_bp.route("/testing/run", methods=["POST"])
@limiter.limit(Config.RATE_LIMIT_ANALYZE)
def run_test_scenario():
    """
    Lightweight AJAX endpoint used only by the Testing page. Runs the
    same analysis pipeline against a short sample resume snippet (no
    file upload involved) and reports parsing/validation status for
    each test scenario.
    """
    logger = current_app.logger
    payload = request.get_json(silent=True) or {}

    target_job_title = (payload.get("role") or "").strip()
    job_description = (payload.get("job_description") or "").strip()
    resume_text = (payload.get("resume_snippet") or "").strip()

    if not target_job_title or not job_description or not resume_text:
        return jsonify({"success": False, "stage": "input_validation", "error": "Missing test scenario data."}), 400

    try:
        result = run_analysis(target_job_title, job_description, resume_text, logger=logger)
    except AnalysisPipelineError as exc:
        return jsonify({
            "success": False,
            "stage": exc.stage,
            "error": str(exc),
            "json_parsing_status": "failed" if exc.stage in ("json_parsing", "llm_call") else "passed",
            "schema_validation_status": "failed" if exc.stage == "schema_validation" else "n/a",
        }), 200

    analysis = result["analysis"]
    return jsonify({
        "success": True,
        "used_demo_mode": result["used_demo_mode"],
        "json_parsing_status": "passed",
        "schema_validation_status": "passed",
        "overall_resume_score": analysis.overall_resume_score,
        "job_match_score": analysis.job_match_score,
        "matched_skills": analysis.matched_skills,
        "missing_skills": analysis.missing_skills,
        "final_assessment": analysis.final_assessment,
    })


def _load_history_or_404(analysis_id: str) -> AnalysisHistory:
    record = db.session.get(AnalysisHistory, analysis_id)
    if record is None:
        abort(404)
    return record


@analysis_bp.route("/results/<analysis_id>")
def results(analysis_id):
    record = _load_history_or_404(analysis_id)
    analysis_dict = json.loads(record.result_json)
    return render_template(
        "results.html",
        analysis=analysis_dict,
        record=record.to_dict(),
    )


@analysis_bp.route("/comparison/<analysis_id>")
def comparison(analysis_id):
    record = _load_history_or_404(analysis_id)
    analysis_dict = json.loads(record.result_json)
    return render_template(
        "comparison.html",
        analysis=analysis_dict,
        record=record.to_dict(),
    )
