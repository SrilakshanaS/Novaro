"""
Feedback Routes.
Handles user feedback submission and retrieval.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.services.feedback_service import submit_feedback, get_user_feedbacks

feedback_bp = Blueprint("feedback", __name__)


@feedback_bp.route("/api/submit-feedback", methods=["POST"])
@jwt_required()
def submit():
    """
    Submit feedback for a course or recommendation.
    
    Request Body:
        {
            "course_id": "string",
            "rating": int 1-5 (optional),
            "liked": bool (optional),
            "comment": "string" (optional)
        }
    
    Returns:
        201: {"feedback": {...}, "message": "..."}
        400: {"error": "..."}
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        course_id = data.get("course_id")
        if not course_id:
            return jsonify({"error": "course_id is required"}), 400
        
        rating = data.get("rating")
        liked = data.get("liked")
        comment = data.get("comment", "")
        
        feedback, error = submit_feedback(
            user_id=user_id,
            course_id=course_id,
            rating=rating,
            liked=liked,
            comment=comment
        )
        
        if error:
            return jsonify({"error": error}), 400
        
        return jsonify({
            "feedback": feedback,
            "message": "Feedback submitted. Your recommendations will improve!"
        }), 201
    
    except Exception as e:
        return jsonify({"error": f"Failed to submit feedback: {str(e)}"}), 500


@feedback_bp.route("/api/feedbacks", methods=["GET"])
@jwt_required()
def get_feedbacks():
    """
    Get all feedback submitted by the authenticated user.
    
    Returns:
        200: {"feedbacks": [...]}
    """
    try:
        user_id = get_jwt_identity()
        feedbacks = get_user_feedbacks(user_id)
        return jsonify({"feedbacks": feedbacks}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch feedbacks: {str(e)}"}), 500
