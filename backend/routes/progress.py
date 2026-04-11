"""
Progress Routes.
Handles activity tracking, progress fetching, course listing, and analytics.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.services.progress_service import (
    log_activity, get_user_progress, get_analytics, get_all_courses
)
from backend.services.user_service import get_user_by_id, update_user_profile

progress_bp = Blueprint("progress", __name__)


@progress_bp.route("/api/update-progress", methods=["POST"])
@jwt_required()
def update_progress():
    """
    Log a user activity event (course view, quiz score, completion).
    
    Request Body:
        {
            "course_id": "string",
            "action": "view|quiz|complete",
            "time_spent_minutes": int (optional),
            "quiz_score": int 0-100 (optional, for quiz actions)
        }
    
    Returns:
        201: {"activity": {...}, "message": "..."}
        400: {"error": "..."}
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        course_id = data.get("course_id")
        action = data.get("action")
        time_spent = data.get("time_spent_minutes", 0)
        quiz_score = data.get("quiz_score")
        
        if not course_id or not action:
            return jsonify({"error": "course_id and action are required"}), 400
        
        activity, error = log_activity(
            user_id=user_id,
            course_id=course_id,
            action=action,
            time_spent_minutes=time_spent,
            quiz_score=quiz_score
        )
        
        if error:
            return jsonify({"error": error}), 400
        
        return jsonify({
            "activity": activity,
            "message": "Progress updated successfully"
        }), 201
    
    except Exception as e:
        return jsonify({"error": f"Failed to update progress: {str(e)}"}), 500


@progress_bp.route("/api/profile", methods=["GET"])
@jwt_required()
def get_profile():
    """
    Get user profile with aggregated progress statistics.
    
    Returns:
        200: {"user": {...}, "progress": {...}}
    """
    try:
        user_id = get_jwt_identity()
        
        user = get_user_by_id(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        progress = get_user_progress(user_id)
        
        return jsonify({
            "user": user,
            "progress": progress
        }), 200
    
    except Exception as e:
        return jsonify({"error": f"Failed to get profile: {str(e)}"}), 500


@progress_bp.route("/api/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    """
    Update user profile.
    
    Request Body:
        {
            "name": "string" (optional),
            "skills": ["string"] (optional),
            "interests": ["string"] (optional),
            "learning_goals": ["string"] (optional),
            "skill_level": "string" (optional)
        }
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        user, error = update_user_profile(user_id, data)
        
        if error:
            return jsonify({"error": error}), 400
        
        return jsonify({"user": user, "message": "Profile updated"}), 200
    
    except Exception as e:
        return jsonify({"error": f"Failed to update profile: {str(e)}"}), 500


@progress_bp.route("/api/courses", methods=["GET"])
@jwt_required()
def list_courses():
    """
    Get all available courses.
    
    Returns:
        200: {"courses": [...]}
    """
    try:
        courses = get_all_courses()
        return jsonify({"courses": courses}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch courses: {str(e)}"}), 500


@progress_bp.route("/api/analytics", methods=["GET"])
@jwt_required()
def analytics():
    """
    Get detailed analytics data for progress charts.
    
    Returns:
        200: {
            "quiz_timeline": [...],
            "category_time": {...},
            "skill_radar": {...},
            "weekly_activity": {...}
        }
    """
    try:
        user_id = get_jwt_identity()
        data = get_analytics(user_id)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch analytics: {str(e)}"}), 500
