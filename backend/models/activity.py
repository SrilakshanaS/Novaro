"""
Activity model helpers.
Serialization for user activity documents.
"""
from datetime import datetime
from bson import ObjectId


def create_activity_doc(user_id, course_id, action, time_spent_minutes=0, quiz_score=None):
    """
    Create an activity document for MongoDB.
    
    Args:
        user_id: User's ObjectId (string)
        course_id: Course's ObjectId (string)
        action: One of 'view', 'complete', 'quiz'
        time_spent_minutes: Time spent in minutes
        quiz_score: Quiz score (0-100) if action is 'quiz'
    
    Returns:
        dict: Activity document
    """
    return {
        "user_id": ObjectId(user_id),
        "course_id": ObjectId(course_id),
        "action": action,
        "time_spent_minutes": time_spent_minutes,
        "quiz_score": quiz_score,
        "timestamp": datetime.utcnow()
    }


def serialize_activity(activity_doc):
    """Convert activity document to JSON-serializable dict."""
    if not activity_doc:
        return None
    return {
        "id": str(activity_doc["_id"]),
        "user_id": str(activity_doc.get("user_id", "")),
        "course_id": str(activity_doc.get("course_id", "")),
        "action": activity_doc.get("action", ""),
        "time_spent_minutes": activity_doc.get("time_spent_minutes", 0),
        "quiz_score": activity_doc.get("quiz_score"),
        "timestamp": activity_doc.get("timestamp", "").isoformat() if activity_doc.get("timestamp") else None
    }
