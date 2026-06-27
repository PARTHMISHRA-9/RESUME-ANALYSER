from flask import Blueprint
from app.controllers import auth_controller
from app.middleware.auth_middleware import token_required

auth_bp = Blueprint("auth", __name__)

auth_bp.post("/register")(auth_controller.register)
auth_bp.post("/login")(auth_controller.login)
auth_bp.post("/refresh-token")(auth_controller.refresh)
auth_bp.post("/logout")(token_required(auth_controller.logout))

