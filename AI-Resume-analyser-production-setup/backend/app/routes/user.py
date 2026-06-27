from flask import Blueprint
from app.controllers import user_controller
from app.middleware.auth_middleware import token_required

user_bp = Blueprint("user", __name__)

user_bp.get("/profile")(token_required(user_controller.get_profile))
user_bp.put("/profile")(token_required(user_controller.update_profile))
user_bp.post("/profile-picture")(token_required(user_controller.upload_profile_picture))
user_bp.post("/change-password")(token_required(user_controller.change_password))
user_bp.delete("/account")(token_required(user_controller.delete_account))
user_bp.get("/stats")(token_required(user_controller.get_stats))

