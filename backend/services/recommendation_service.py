"""
Recommendation Service.
Orchestrates the ML recommendation pipeline:
1. Fetches all needed data from MongoDB
2. Runs the hybrid recommendation engine
3. Stores results
4. Returns formatted response
"""
from datetime import datetime
from bson import ObjectId
from backend.database.db import get_db
from backend.models.course import serialize_course
from models.recommendation_engine import generate_recommendations


def get_recommendations(user_id):
    """
    Generate and return personalized recommendations for a user.
    
    This is the main entry point called by the API route.
    It fetches all data, runs the ML pipeline, stores results,
    and returns a rich response.
    
    Args:
        user_id: User's ObjectId string
    
    Returns:
        dict: {
            "recommended_courses": [...with full course data...],
            "learning_path": [...ordered sequence...],
            "confidence_avg": float,
            "generated_at": str
        }
    """
    db = get_db()
    
    # ── Fetch target user ──
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        return None
    
    # ── Fetch all data needed for ML ──
    user_activities = list(db.user_activity.find({"user_id": ObjectId(user_id)}))
    user_feedbacks = list(db.feedback.find({"user_id": ObjectId(user_id)}))
    all_users = list(db.users.find())
    all_activities = list(db.user_activity.find())
    all_feedbacks = list(db.feedback.find())
    courses = list(db.courses.find())
    
    # ── Run ML recommendation engine ──
    result = generate_recommendations(
        user=user,
        activities=user_activities,
        feedbacks=user_feedbacks,
        all_users=all_users,
        all_activities=all_activities,
        all_feedbacks=all_feedbacks,
        courses=courses
    )
    
    # ── Enrich recommendations with full course data ──
    courses_lookup = {str(c["_id"]): c for c in courses}
    enriched_courses = []
    for rec in result["recommended_courses"]:
        course = courses_lookup.get(rec["course_id"])
        if course:
            course_data = serialize_course(course)
            course_data["confidence"] = rec["confidence"]
            course_data["reason"] = rec["reason"]
            enriched_courses.append(course_data)
    
    # ── Store recommendations in DB ──
    rec_doc = {
        "user_id": ObjectId(user_id),
        "recommended_courses": [
            {
                "course_id": ObjectId(r["course_id"]),
                "confidence": r["confidence"],
                "reason": r["reason"]
            }
            for r in result["recommended_courses"]
        ],
        "learning_path": [
            ObjectId(item["course_id"]) for item in result["learning_path"]
        ],
        "generated_at": datetime.utcnow()
    }
    db.recommendations.insert_one(rec_doc)
    
    return {
        "recommended_courses": enriched_courses,
        "learning_path": result["learning_path"],
        "confidence_avg": result["confidence_avg"],
        "generated_at": datetime.utcnow().isoformat()
    }
