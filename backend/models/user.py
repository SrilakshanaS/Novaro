"""
User model helpers.
Provides validation and serialization for user documents.
"""
from datetime import datetime
from bson import ObjectId


def create_user_doc(name, email, password_hash, skills=None, interests=None,
                    learning_goals=None, skill_level="beginner"):
    """
    Create a user document ready for MongoDB insertion.
    
    Args:
        name: User's display name
        email: Unique email address
        password_hash: Bcrypt hashed password
        skills: List of skill tags
        interests: List of interest tags
        learning_goals: List of learning goals
        skill_level: beginner, intermediate, or advanced
    
    Returns:
        dict: User document
    """
    return {
        "name": name,
        "email": email.lower().strip(),
        "password_hash": password_hash,
        "skills": skills or [],
        "interests": interests or [],
        "learning_goals": learning_goals or [],
        "skill_level": skill_level,
        "psychological_assessment": None,
        "subject_assessments": [],
        "onboarding_completed": False,
        "created_at": datetime.utcnow()
    }


def serialize_user(user_doc):
    """
    Convert MongoDB user document to JSON-serializable dict.
    Strips sensitive fields like password_hash.
    """
    if not user_doc:
        return None
    psych = user_doc.get("psychological_assessment")
    if psych and isinstance(psych.get("completed_at"), datetime):
        psych = {**psych, "completed_at": psych["completed_at"].isoformat()}

    subj_list = []
    for s in user_doc.get("subject_assessments", []):
        entry = {**s}
        if isinstance(entry.get("completed_at"), datetime):
            entry["completed_at"] = entry["completed_at"].isoformat()
        subj_list.append(entry)

    return {
        "id": str(user_doc["_id"]),
        "name": user_doc.get("name", ""),
        "email": user_doc.get("email", ""),
        "skills": user_doc.get("skills", []),
        "interests": user_doc.get("interests", []),
        "learning_goals": user_doc.get("learning_goals", []),
        "skill_level": user_doc.get("skill_level", "beginner"),
        "psychological_assessment": psych,
        "subject_assessments": subj_list,
        "onboarding_completed": user_doc.get("onboarding_completed", False),
        "created_at": user_doc.get("created_at", "").isoformat() if user_doc.get("created_at") else None
    }
