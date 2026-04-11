"""
AI Smart Study — Flask Application Entry Point.
Configures and runs the Flask server with all routes,
JWT authentication, CORS, and static file serving.
"""
import sys
import os

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, send_from_directory
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from backend.config import Config


def create_app():
    """Application factory pattern."""
    
    app = Flask(
        __name__,
        static_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend'),
        static_url_path=''
    )
    
    # ── Configuration ──
    app.config["SECRET_KEY"] = Config.SECRET_KEY
    app.config["JWT_SECRET_KEY"] = Config.JWT_SECRET_KEY
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = Config.JWT_ACCESS_TOKEN_EXPIRES
    
    # ── Extensions ──
    CORS(app, supports_credentials=True)
    JWTManager(app)
    
    # ── Register Blueprints ──
    from backend.routes.auth import auth_bp
    from backend.routes.recommendations import recommendations_bp
    from backend.routes.progress import progress_bp
    from backend.routes.feedback import feedback_bp
    from backend.routes.assessment import assessment_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(assessment_bp)
    
    # ── Serve Frontend ──
    @app.route("/")
    def serve_index():
        """Serve the login/register page."""
        return send_from_directory(app.static_folder, "index.html")
    
    @app.route("/dashboard")
    def serve_dashboard():
        """Serve the main dashboard."""
        return send_from_directory(app.static_folder, "dashboard.html")
    
    @app.route("/onboarding")
    def serve_onboarding():
        """Serve the onboarding assessment page."""
        return send_from_directory(app.static_folder, "onboarding.html")
    
    # ── Health Check ──
    @app.route("/api/health")
    def health():
        """Health check endpoint."""
        return {"status": "ok", "service": "AI Smart Study"}, 200
    
    return app


if __name__ == "__main__":
    app = create_app()
    print("\n🧠 AI Smart Study Server Starting...")
    print("   📍 http://localhost:5000")
    print("   📍 Dashboard: http://localhost:5000/dashboard")
    print("   📍 API Health: http://localhost:5000/api/health\n")
    app.run(debug=Config.DEBUG, host="0.0.0.0", port=5000)
