"""
User Service.
Handles user registration, authentication, and profile management.
"""
import bcrypt
from bson import ObjectId
from backend.database.db import get_db
from backend.models.user import create_user_doc, serialize_user


def register_user(name, email, password, skills=None, interests=None,
                  learning_goals=None, skill_level="beginner"):
    """
    Register a new user.
    
    Args:
        name: Display name
        email: Email address (must be unique)
        password: Plain text password (will be hashed)
        skills: Optional list of skill tags
        interests: Optional list of interest tags
        learning_goals: Optional list of learning goals
        skill_level: beginner/intermediate/advanced
    
    Returns:
        tuple: (user_doc, error_message)
    """
    db = get_db()
    
    # Check if email already exists
    existing = db.users.find_one({"email": email.lower().strip()})
    if existing:
        return None, "Email already registered"
    
    # Validate input
    if not name or not email or not password:
        return None, "Name, email, and password are required"
    
    if len(password) < 6:
        return None, "Password must be at least 6 characters"
    
    # Hash password
    password_hash = bcrypt.hashpw(
        password.encode('utf-8'), bcrypt.gensalt()
    ).decode('utf-8')
    
    # Create and insert user document
    user_doc = create_user_doc(
        name=name,
        email=email,
        password_hash=password_hash,
        skills=skills or [],
        interests=interests or [],
        learning_goals=learning_goals or [],
        skill_level=skill_level
    )
    
    result = db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    return serialize_user(user_doc), None


def authenticate_user(email, password):
    """
    Authenticate a user by email and password.
    
    Args:
        email: User's email
        password: Plain text password
    
    Returns:
        tuple: (user_doc, error_message)
    """
    db = get_db()
    
    user = db.users.find_one({"email": email.lower().strip()})
    if not user:
        return None, "Invalid email or password"
    
    # Verify password
    if not bcrypt.checkpw(password.encode('utf-8'),
                          user["password_hash"].encode('utf-8')):
        return None, "Invalid email or password"
    
    return serialize_user(user), None


def get_user_by_id(user_id):
    """Get a user by their ID."""
    db = get_db()
    try:
        user = db.users.find_one({"_id": ObjectId(user_id)})
        return serialize_user(user)
    except Exception:
        return None


def get_user_doc_by_id(user_id):
    """Get raw user document by ID (for ML pipeline)."""
    db = get_db()
    try:
        return db.users.find_one({"_id": ObjectId(user_id)})
    except Exception:
        return None


def update_user_profile(user_id, updates):
    """
    Update user profile fields.
    
    Args:
        user_id: User's ObjectId string
        updates: dict of fields to update (skills, interests, learning_goals, skill_level)
    
    Returns:
        tuple: (updated_user, error_message)
    """
    db = get_db()
    
    # Only allow safe fields to be updated
    allowed_fields = {"skills", "interests", "learning_goals", "skill_level", "name",
                       "onboarding_completed", "psychological_assessment", "subject_assessments"}
    safe_updates = {k: v for k, v in updates.items() if k in allowed_fields}
    
    if not safe_updates:
        return None, "No valid fields to update"
    
    db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": safe_updates}
    )
    
    return get_user_by_id(user_id), None
