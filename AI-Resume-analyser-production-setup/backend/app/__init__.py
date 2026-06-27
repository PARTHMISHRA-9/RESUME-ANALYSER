from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.database.mongodb import init_db
from app.middleware.error_handler import register_error_handlers
from app.routes.auth import auth_bp
from app.routes.user import user_bp
from app.routes.resume import resume_bp
from app.routes.analysis import analysis_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(
        app,
        resources={r"/api/*": {"origins": Config.CORS_ORIGINS}},
        supports_credentials=True,
    )

    init_db(app)
    register_error_handlers(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(user_bp, url_prefix="/api/user")
    app.register_blueprint(resume_bp, url_prefix="/api/resume")
    app.register_blueprint(analysis_bp, url_prefix="/api/analysis")

    @app.get("/health")
    def health():
        return {"status": "OK", "service": "AI Resume Analyzer"}

    return app
