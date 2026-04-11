"""
Feedback Service.
Handles user feedback on courses and recommendations.
Feedback data is fed back into the ML model to improve suggestions.
"""
from datetime import datetime
from bson import ObjectId
from backend.database.db import get_db


def submit_feedback(user_id, course_id, rating=None, liked=None, comment=""):
    """
    Submit user feedback on a course.
    
    Args:
        user_id: User's ObjectId string
        course_id: Course's ObjectId string
        rating: Rating from 1-5 (optional)
        liked: Boolean like/dislike (optional)
        comment: Text comment (optional)
    
    Returns:
        tuple: (feedback_doc, error_message)
    """
    db = get_db()
    
    # Validate course exists
    course = db.courses.find_one({"_id": ObjectId(course_id)})
    if not course:
        return None, "Course not found"
    
    # Validate rating
    if rating is not None and (rating < 1 or rating > 5):
        return None, "Rating must be between 1 and 5"
    
    # Check if user already gave feedback for this course
    existing = db.feedback.find_one({
        "user_id": ObjectId(user_id),
        "course_id": ObjectId(course_id)
    })
    
    feedback_data = {
        "user_id": ObjectId(user_id),
        "course_id": ObjectId(course_id),
        "timestamp": datetime.utcnow()
    }
    
    if rating is not None:
        feedback_data["rating"] = rating
    if liked is not None:
        feedback_data["liked"] = liked
    if comment:
        feedback_data["comment"] = comment
    
    if existing:
        # Update existing feedback
        db.feedback.update_one(
            {"_id": existing["_id"]},
            {"$set": feedback_data}
        )
        feedback_data["_id"] = existing["_id"]
    else:
        # Insert new feedback
        result = db.feedback.insert_one(feedback_data)
        feedback_data["_id"] = result.inserted_id
    
    return {
        "id": str(feedback_data["_id"]),
        "user_id": user_id,
        "course_id": course_id,
        "rating": rating,
        "liked": liked,
        "comment": comment,
        "message": "Feedback submitted successfully. Recommendations will adapt."
    }, None


def get_user_feedbacks(user_id):
    """
    Get all feedback submitted by a user.
    
    Returns:
        list: Feedback documents with course titles
    """
    db = get_db()
    
    feedbacks = list(db.feedback.find({"user_id": ObjectId(user_id)}))
    result = []
    
    for fb in feedbacks:
        course = db.courses.find_one({"_id": fb["course_id"]})
        result.append({
            "id": str(fb["_id"]),
            "course_id": str(fb["course_id"]),
            "course_title": course.get("title", "Unknown") if course else "Unknown",
            "rating": fb.get("rating"),
            "liked": fb.get("liked"),
            "comment": fb.get("comment", ""),
            "timestamp": fb.get("timestamp", "").isoformat() if fb.get("timestamp") else None
        })
    
    return result
