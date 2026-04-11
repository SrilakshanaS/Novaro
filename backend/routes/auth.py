"""
Authentication Routes.
Handles user registration and login with JWT token issuance.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from backend.services.user_service import register_user, authenticate_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/api/register", methods=["POST"])
def register():
    """
    Register a new user.
    
    Request Body:
        {
            "name": "string",
            "email": "string",
            "password": "string",
            "skills": ["string"],        (optional)
            "interests": ["string"],     (optional)
            "learning_goals": ["string"],(optional)
            "skill_level": "string"      (optional, default: "beginner")
        }
    
    Returns:
        201: {"user": {...}, "access_token": "..."}
        400: {"error": "..."}
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        password = data.get("password", "")
        skills = data.get("skills", [])
        interests = data.get("interests", [])
        learning_goals = data.get("learning_goals", [])
        skill_level = data.get("skill_level", "beginner")
        
        # Register user
        user, error = register_user(
            name=name,
            email=email,
            password=password,
            skills=skills,
            interests=interests,
            learning_goals=learning_goals,
            skill_level=skill_level
        )
        
        if error:
            return jsonify({"error": error}), 400
        
        # Create JWT token
        access_token = create_access_token(identity=user["id"])
        
        return jsonify({
            "user": user,
            "access_token": access_token,
            "message": "Registration successful"
        }), 201
    
    except Exception as e:
        return jsonify({"error": f"Registration failed: {str(e)}"}), 500


@auth_bp.route("/api/login", methods=["POST"])
def login():
    """
    Authenticate a user and return JWT token.
    
    Request Body:
        {
            "email": "string",
            "password": "string"
        }
    
    Returns:
        200: {"user": {...}, "access_token": "..."}
        401: {"error": "..."}
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        email = data.get("email", "").strip()
        password = data.get("password", "")
        
        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400
        
        # Authenticate
        user, error = authenticate_user(email, password)
        
        if error:
            return jsonify({"error": error}), 401
        
        # Create JWT token
        access_token = create_access_token(identity=user["id"])
        
        return jsonify({
            "user": user,
            "access_token": access_token,
            "message": "Login successful"
        }), 200
    
    except Exception as e:
        return jsonify({"error": f"Login failed: {str(e)}"}), 500
