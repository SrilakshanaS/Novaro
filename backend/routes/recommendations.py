"""
Recommendation Routes.
Serves personalized course recommendations from the ML engine.
"""
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.services.recommendation_service import get_recommendations

recommendations_bp = Blueprint("recommendations", __name__)


@recommendations_bp.route("/api/get-recommendations", methods=["GET"])
@jwt_required()
def get_user_recommendations():
    """
    Get personalized course recommendations for the authenticated user.
    
    Triggers the full ML pipeline:
    1. Feature extraction from user profile + activity
    2. Content-based filtering (TF-IDF cosine similarity)
    3. Collaborative filtering (SVD + KNN)
    4. Hybrid merging with adaptive weights
    5. Learning path generation
    
    Returns:
        200: {
            "recommended_courses": [{...course with confidence/reason}],
            "learning_path": [{...ordered course sequence}],
            "confidence_avg": float,
            "generated_at": str
        }
        500: {"error": "..."}
    """
    try:
        user_id = get_jwt_identity()
        
        result = get_recommendations(user_id)
        
        if result is None:
            return jsonify({"error": "User not found"}), 404
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"error": f"Failed to generate recommendations: {str(e)}"}), 500
