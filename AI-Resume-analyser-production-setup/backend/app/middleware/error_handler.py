from jwt import ExpiredSignatureError, InvalidTokenError
from pymongo.errors import DuplicateKeyError
from werkzeug.exceptions import RequestEntityTooLarge
from app.utils.app_error import AppError


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        return {"success": False, "message": error.message, "details": error.details}, error.status_code

    @app.errorhandler(DuplicateKeyError)
    def handle_duplicate(error):
        return {"success": False, "message": "A record with this value already exists"}, 409

    @app.errorhandler(ExpiredSignatureError)
    def handle_expired(error):
        return {"success": False, "message": "Token has expired"}, 401

    @app.errorhandler(InvalidTokenError)
    def handle_invalid_token(error):
        return {"success": False, "message": "Invalid token"}, 401

    @app.errorhandler(RequestEntityTooLarge)
    def handle_large_file(error):
        return {"success": False, "message": "Uploaded file is too large"}, 413

    @app.errorhandler(404)
    def handle_not_found(error):
        return {"success": False, "message": "Route not found"}, 404

    @app.errorhandler(Exception)
    def handle_unexpected(error):
        app.logger.exception(error)
        return {"success": False, "message": "Internal server error"}, 500
