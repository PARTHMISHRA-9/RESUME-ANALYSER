from flask import g, request
from bson import ObjectId
from bson.errors import InvalidId

from app.database.mongodb import get_db
from app.services.ats_engine import analyze_resume as run_ats
from app.services.gemini_service import GeminiService
from app.utils.app_error import AppError
from app.utils.serializers import serialize_doc


def _owned_analysis(analysis_id):
    try:
        object_id = ObjectId(analysis_id)
    except (InvalidId, TypeError):
        raise AppError("Analysis not found", 404)

    analysis = get_db().analyses.find_one({"_id": object_id, "user_id": g.current_user["_id"]})
    if not analysis:
        raise AppError("Analysis not found", 404)
    return analysis


def list_analyses():
    page = max(int(request.args.get("page", 1)), 1)
    limit = min(max(int(request.args.get("limit", 10)), 1), 50)
    skip = (page - 1) * limit
    query = {"user_id": g.current_user["_id"]}
    db = get_db()
    total = db.analyses.count_documents(query)
    analyses = list(db.analyses.find(query).sort("createdAt", -1).skip(skip).limit(limit))
    return {"success": True, "count": len(analyses), "total": total, "pages": (total + limit - 1) // limit, "analyses": serialize_doc(analyses)}


def get_analysis(analysis_id):
    return {"success": True, "analysis": serialize_doc(_owned_analysis(analysis_id))}


def get_report(analysis_id):
    analysis = _owned_analysis(analysis_id)
    return {"success": True, "report": serialize_doc(analysis.get("report", {}))}


def get_ats_score(resume_id):
    try:
        object_id = ObjectId(resume_id)
    except (InvalidId, TypeError):
        raise AppError("Analysis not found", 404)
    analysis = get_db().analyses.find_one({"resume_id": object_id, "user_id": g.current_user["_id"]}, sort=[("createdAt", -1)])
    if not analysis:
        raise AppError("Analysis not found", 404)
    return {"success": True, "atsScore": analysis.get("atsScore", 0), "matchScore": analysis.get("matchScore", 0)}


def get_keywords(resume_id):
    try:
        object_id = ObjectId(resume_id)
    except (InvalidId, TypeError):
        raise AppError("Analysis not found", 404)
    analysis = get_db().analyses.find_one({"resume_id": object_id, "user_id": g.current_user["_id"]}, sort=[("createdAt", -1)])
    if not analysis:
        raise AppError("Analysis not found", 404)
    return {"success": True, "keywordAnalysis": serialize_doc(analysis.get("keywordAnalysis", {}))}


def get_suggestions(resume_id):
    try:
        object_id = ObjectId(resume_id)
    except (InvalidId, TypeError):
        raise AppError("Analysis not found", 404)
    analysis = get_db().analyses.find_one({"resume_id": object_id, "user_id": g.current_user["_id"]}, sort=[("createdAt", -1)])
    if not analysis:
        raise AppError("Analysis not found", 404)
    return {"success": True, "suggestions": serialize_doc(analysis.get("suggestions", [])), "aiRecommendations": serialize_doc(analysis.get("aiRecommendations", {}))}


def analyze_by_text():
    data = request.get_json(silent=True) or {}
    resume_text = data.get("resumeText", "")
    job_description = data.get("jobDescription", "")
    if not resume_text:
        raise AppError("resumeText is required", 400)
    ats_result = run_ats(resume_text, job_description)
    ai_result = GeminiService().build_recommendations(resume_text, job_description, ats_result)
    return {"success": True, "analysis": {"report": ats_result, "aiRecommendations": ai_result, **ats_result}}


def recommendations():
    data = request.get_json(silent=True) or {}
    resume_text = data.get("resumeText", "")
    job_description = data.get("jobDescription", "")
    if not resume_text:
        raise AppError("resumeText is required", 400)
    ats_result = run_ats(resume_text, job_description)
    return {"success": True, "recommendations": GeminiService().build_recommendations(resume_text, job_description, ats_result)}
