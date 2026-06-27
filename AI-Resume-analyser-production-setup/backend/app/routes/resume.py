from flask import Blueprint
from app.controllers import resume_controller
from app.middleware.auth_middleware import token_required

resume_bp = Blueprint("resume", __name__)

resume_bp.get("", endpoint="list_resumes_root")(token_required(resume_controller.list_resumes))
resume_bp.get("/", endpoint="list_resumes_slash")(token_required(resume_controller.list_resumes))
resume_bp.post("/upload")(token_required(resume_controller.upload_resume))
resume_bp.get("/history")(token_required(resume_controller.list_resumes))
resume_bp.get("/<resume_id>")(token_required(resume_controller.get_resume))
resume_bp.delete("/<resume_id>")(token_required(resume_controller.delete_resume))
resume_bp.get("/<resume_id>/download")(token_required(resume_controller.download_resume))
resume_bp.post("/<resume_id>/analyze")(token_required(resume_controller.analyze_existing_resume))

