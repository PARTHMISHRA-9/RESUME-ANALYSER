import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from flask import g, request, send_file
from bson import ObjectId
from bson.errors import InvalidId
from werkzeug.utils import secure_filename

from app.config import Config
from app.database.mongodb import get_db
from app.services.pdf_parser import extract_text_from_pdf
from app.services.ats_engine import analyze_resume as run_ats
from app.services.gemini_service import GeminiService
from app.utils.app_error import AppError
from app.utils.serializers import serialize_doc
from app.utils.validators import allowed_file


def _owned_resume(resume_id):
    try:
        object_id = ObjectId(resume_id)
    except (InvalidId, TypeError):
        raise AppError("Resume not found", 404)

    resume = get_db().resumes.find_one({"_id": object_id, "user_id": g.current_user["_id"]})
    if not resume:
        raise AppError("Resume not found", 404)
    return resume


def upload_resume():
    if "file" not in request.files:
        raise AppError("PDF resume file is required", 400)
    file = request.files["file"]
    job_description = request.form.get("jobDescription", "")
    if not file.filename or not allowed_file(file.filename):
        raise AppError("Only PDF resumes are supported", 400)

    Path(Config.UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
    original_name = secure_filename(file.filename)
    stored_name = f"{uuid4().hex}_{original_name}"
    path = os.path.join(Config.UPLOAD_FOLDER, stored_name)
    file.save(path)

    db = get_db()
    now = datetime.now(timezone.utc)
    resume_text = extract_text_from_pdf(path)
    resume = {
        "user_id": g.current_user["_id"],
        "fileName": original_name,
        "storedName": stored_name,
        "filePath": path,
        "fileSize": os.path.getsize(path),
        "fileType": "pdf",
        "textContent": resume_text,
        "jobDescription": job_description,
        "analysisStatus": "processing",
        "atsScore": 0,
        "createdAt": now,
        "updatedAt": now,
    }
    resume_id = db.resumes.insert_one(resume).inserted_id
    resume["_id"] = resume_id

    ats_result = run_ats(resume_text, job_description)
    ai_result = GeminiService().build_recommendations(resume_text, job_description, ats_result)
    analysis = {
        "resume_id": resume_id,
        "user_id": g.current_user["_id"],
        "atsScore": ats_result["atsScore"],
        "matchScore": ats_result["matchScore"],
        "keywordAnalysis": ats_result["keywordAnalysis"],
        "sectionAnalysis": ats_result["sectionAnalysis"],
        "scores": ats_result["scores"],
        "suggestions": ats_result["recommendations"],
        "aiRecommendations": ai_result,
        "report": ats_result,
        "createdAt": now,
        "updatedAt": now,
    }
    analysis_id = db.analyses.insert_one(analysis).inserted_id
    analysis["_id"] = analysis_id
    db.resumes.update_one(
        {"_id": resume_id},
        {"$set": {"analysisStatus": "completed", "atsScore": ats_result["atsScore"], "updatedAt": datetime.now(timezone.utc)}},
    )

    resume["analysisStatus"] = "completed"
    resume["atsScore"] = ats_result["atsScore"]
    return {"success": True, "message": "Resume uploaded and analyzed successfully", "resume": serialize_doc(resume), "analysis": serialize_doc(analysis)}, 201


def list_resumes():
    page = max(int(request.args.get("page", 1)), 1)
    limit = min(max(int(request.args.get("limit", 10)), 1), 50)
    skip = (page - 1) * limit
    db = get_db()
    query = {"user_id": g.current_user["_id"]}
    total = db.resumes.count_documents(query)
    resumes = list(db.resumes.find(query, {"textContent": 0}).sort("createdAt", -1).skip(skip).limit(limit))
    return {"success": True, "count": len(resumes), "total": total, "pages": (total + limit - 1) // limit, "resumes": serialize_doc(resumes)}


def get_resume(resume_id):
    resume = _owned_resume(resume_id)
    analysis = get_db().analyses.find_one({"resume_id": resume["_id"], "user_id": g.current_user["_id"]})
    return {"success": True, "resume": serialize_doc(resume), "analysis": serialize_doc(analysis) if analysis else None}


def delete_resume(resume_id):
    resume = _owned_resume(resume_id)
    if os.path.exists(resume.get("filePath", "")):
        os.remove(resume["filePath"])
    db = get_db()
    db.analyses.delete_many({"resume_id": resume["_id"], "user_id": g.current_user["_id"]})
    db.resumes.delete_one({"_id": resume["_id"]})
    return {"success": True, "message": "Resume deleted successfully"}


def download_resume(resume_id):
    resume = _owned_resume(resume_id)
    if not os.path.exists(resume.get("filePath", "")):
        raise AppError("Resume file is missing from storage", 404)
    return send_file(resume["filePath"], as_attachment=True, download_name=resume["fileName"])


def analyze_existing_resume(resume_id):
    resume = _owned_resume(resume_id)
    data = request.get_json(silent=True) or {}
    job_description = data.get("jobDescription", resume.get("jobDescription", ""))
    ats_result = run_ats(resume["textContent"], job_description)
    ai_result = GeminiService().build_recommendations(resume["textContent"], job_description, ats_result)
    now = datetime.now(timezone.utc)
    analysis = {
        "resume_id": resume["_id"],
        "user_id": g.current_user["_id"],
        "atsScore": ats_result["atsScore"],
        "matchScore": ats_result["matchScore"],
        "keywordAnalysis": ats_result["keywordAnalysis"],
        "sectionAnalysis": ats_result["sectionAnalysis"],
        "scores": ats_result["scores"],
        "suggestions": ats_result["recommendations"],
        "aiRecommendations": ai_result,
        "report": ats_result,
        "createdAt": now,
        "updatedAt": now,
    }
    result = get_db().analyses.insert_one(analysis)
    analysis["_id"] = result.inserted_id
    get_db().resumes.update_one({"_id": resume["_id"]}, {"$set": {"atsScore": ats_result["atsScore"], "jobDescription": job_description, "analysisStatus": "completed", "updatedAt": now}})
    return {"success": True, "message": "Analysis completed", "analysis": serialize_doc(analysis)}
