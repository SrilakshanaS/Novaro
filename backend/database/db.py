"""
MongoDB connection manager.
Provides a singleton database connection used across the application.
"""
from pymongo import MongoClient
from backend.config import Config

# Module-level singleton
_client = None
_db = None


def get_db():
    """
    Returns the MongoDB database instance.
    Creates the connection on first call, reuses it afterward.
    """
    global _client, _db
    if _db is None:
        _client = MongoClient(Config.MONGO_URI)
        _db = _client[Config.MONGO_DB_NAME]
        # Create indexes for performance
        _ensure_indexes(_db)
    return _db


def _ensure_indexes(db):
    """Create necessary indexes for query performance."""
    # Unique email for users
    db.users.create_index("email", unique=True)
    # Compound index for user activity lookups
    db.user_activity.create_index([("user_id", 1), ("timestamp", -1)])
    # Index for recommendations by user
    db.recommendations.create_index([("user_id", 1), ("generated_at", -1)])
    # Index for feedback lookups
    db.feedback.create_index([("user_id", 1), ("course_id", 1)])


def close_db():
    """Close the MongoDB connection."""
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
