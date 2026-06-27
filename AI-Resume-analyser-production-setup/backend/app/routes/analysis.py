from flask import Blueprint
from app.controllers import analysis_controller
from app.middleware.auth_middleware import token_required

analysis_bp = Blueprint("analysis", __name__)

analysis_bp.get("")(token_required(analysis_controller.list_analyses))
analysis_bp.post("/analyze")(token_required(analysis_controller.analyze_by_text))
analysis_bp.post("/recommendations")(token_required(analysis_controller.recommendations))
analysis_bp.get("/ats-score/<resume_id>")(token_required(analysis_controller.get_ats_score))
analysis_bp.get("/keywords/<resume_id>")(token_required(analysis_controller.get_keywords))
analysis_bp.get("/suggestions/<resume_id>")(token_required(analysis_controller.get_suggestions))
analysis_bp.get("/<analysis_id>")(token_required(analysis_controller.get_analysis))
analysis_bp.get("/<analysis_id>/report")(token_required(analysis_controller.get_report))

