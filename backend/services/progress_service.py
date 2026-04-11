"""
Progress Service.
Handles user activity tracking, progress aggregation,
and analytics computation.
"""
from datetime import datetime, timedelta
from bson import ObjectId
from backend.database.db import get_db
from backend.models.activity import create_activity_doc, serialize_activity
from backend.models.course import serialize_course


def log_activity(user_id, course_id, action, time_spent_minutes=0, quiz_score=None):
    """
    Log a user activity event.
    
    Args:
        user_id: User's ObjectId string
        course_id: Course's ObjectId string
        action: 'view', 'complete', or 'quiz'
        time_spent_minutes: Minutes spent
        quiz_score: Quiz score (0-100) if applicable
    
    Returns:
        tuple: (activity_doc, error_message)
    """
    db = get_db()
    
    # Validate action type
    valid_actions = {"view", "complete", "quiz"}
    if action not in valid_actions:
        return None, f"Invalid action. Must be one of: {valid_actions}"
    
    # Validate course exists
    course = db.courses.find_one({"_id": ObjectId(course_id)})
    if not course:
        return None, "Course not found"
    
    # Create and insert activity
    activity = create_activity_doc(
        user_id=user_id,
        course_id=course_id,
        action=action,
        time_spent_minutes=time_spent_minutes,
        quiz_score=quiz_score
    )
    
    result = db.user_activity.insert_one(activity)
    activity["_id"] = result.inserted_id
    
    return serialize_activity(activity), None


def get_user_progress(user_id):
    """
    Get aggregated progress statistics for a user.
    
    Returns:
        dict: Progress summary with stats and recent activity
    """
    db = get_db()
    uid = ObjectId(user_id)
    
    # All activities for this user
    activities = list(db.user_activity.find(
        {"user_id": uid}
    ).sort("timestamp", -1))
    
    if not activities:
        return {
            "total_courses_viewed": 0,
            "total_time_minutes": 0,
            "avg_quiz_score": 0,
            "total_quizzes": 0,
            "courses_completed": 0,
            "recent_activity": [],
            "category_progress": {}
        }
    
    # Aggregate stats
    courses_viewed = set()
    courses_completed = set()
    total_time = 0
    quiz_scores = []
    
    for act in activities:
        courses_viewed.add(str(act["course_id"]))
        total_time += act.get("time_spent_minutes", 0)
        
        if act["action"] == "quiz" and act.get("quiz_score") is not None:
            quiz_scores.append(act["quiz_score"])
        
        if act["action"] == "complete":
            courses_completed.add(str(act["course_id"]))
    
    # Per-category progress
    category_progress = _compute_category_progress(activities, db)
    
    # Recent activity (last 10)
    recent = []
    for act in activities[:10]:
        course = db.courses.find_one({"_id": act["course_id"]})
        recent.append({
            "action": act["action"],
            "course_title": course.get("title", "Unknown") if course else "Unknown",
            "course_id": str(act["course_id"]),
            "time_spent_minutes": act.get("time_spent_minutes", 0),
            "quiz_score": act.get("quiz_score"),
            "timestamp": act.get("timestamp", "").isoformat() if act.get("timestamp") else None
        })
    
    return {
        "total_courses_viewed": len(courses_viewed),
        "total_time_minutes": total_time,
        "avg_quiz_score": round(sum(quiz_scores) / len(quiz_scores), 1) if quiz_scores else 0,
        "total_quizzes": len(quiz_scores),
        "courses_completed": len(courses_completed),
        "recent_activity": recent,
        "category_progress": category_progress
    }


def get_analytics(user_id):
    """
    Get detailed analytics data for charts.
    
    Returns:
        dict: Time-series data for progress charts
    """
    db = get_db()
    uid = ObjectId(user_id)
    
    activities = list(db.user_activity.find(
        {"user_id": uid}
    ).sort("timestamp", 1))
    
    # ── Quiz score timeline ──
    quiz_timeline = []
    for act in activities:
        if act["action"] == "quiz" and act.get("quiz_score") is not None:
            course = db.courses.find_one({"_id": act["course_id"]})
            quiz_timeline.append({
                "date": act["timestamp"].strftime("%Y-%m-%d") if act.get("timestamp") else "",
                "score": act["quiz_score"],
                "course": course.get("title", "Unknown") if course else "Unknown"
            })
    
    # ── Time spent per category ──
    category_time = {}
    for act in activities:
        course = db.courses.find_one({"_id": act["course_id"]})
        if course:
            cat = course.get("category", "Unknown")
            category_time[cat] = category_time.get(cat, 0) + act.get("time_spent_minutes", 0)
    
    # ── Skill radar data ──
    category_scores = {}
    category_counts = {}
    for act in activities:
        if act["action"] == "quiz" and act.get("quiz_score") is not None:
            course = db.courses.find_one({"_id": act["course_id"]})
            if course:
                cat = course.get("category", "Unknown")
                category_scores[cat] = category_scores.get(cat, 0) + act["quiz_score"]
                category_counts[cat] = category_counts.get(cat, 0) + 1
    
    skill_radar = {}
    for cat in category_scores:
        if category_counts[cat] > 0:
            skill_radar[cat] = round(category_scores[cat] / category_counts[cat], 1)
    
    # ── Weekly activity ──
    weekly = _compute_weekly_activity(activities)
    
    return {
        "quiz_timeline": quiz_timeline,
        "category_time": category_time,
        "skill_radar": skill_radar,
        "weekly_activity": weekly
    }


def get_all_courses():
    """Get all courses from the database."""
    db = get_db()
    courses = list(db.courses.find())
    return [serialize_course(c) for c in courses]


def _compute_category_progress(activities, db):
    """Compute per-category progress percentages."""
    category_data = {}
    
    for act in activities:
        course = db.courses.find_one({"_id": act["course_id"]})
        if not course:
            continue
        cat = course.get("category", "Unknown")
        if cat not in category_data:
            category_data[cat] = {"views": 0, "quizzes": 0, "completions": 0, "total_score": 0}
        
        if act["action"] == "view":
            category_data[cat]["views"] += 1
        elif act["action"] == "quiz":
            category_data[cat]["quizzes"] += 1
            if act.get("quiz_score") is not None:
                category_data[cat]["total_score"] += act["quiz_score"]
        elif act["action"] == "complete":
            category_data[cat]["completions"] += 1
    
    result = {}
    for cat, data in category_data.items():
        avg_score = (data["total_score"] / data["quizzes"]) if data["quizzes"] > 0 else 0
        result[cat] = {
            "views": data["views"],
            "quizzes": data["quizzes"],
            "completions": data["completions"],
            "avg_score": round(avg_score, 1)
        }
    
    return result


def _compute_weekly_activity(activities):
    """Compute activity count per day for the last 7 days."""
    now = datetime.utcnow()
    weekly = {}
    
    for i in range(7):
        day = (now - timedelta(days=i)).strftime("%Y-%m-%d")
        weekly[day] = 0
    
    for act in activities:
        if act.get("timestamp"):
            day = act["timestamp"].strftime("%Y-%m-%d")
            if day in weekly:
                weekly[day] += 1
    
    return weekly
