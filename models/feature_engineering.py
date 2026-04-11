"""
Feature Engineering Module.
Extracts and preprocesses features from user data and course data
for use in the recommendation engine.
"""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


# Difficulty level mapping
DIFFICULTY_MAP = {"beginner": 0, "intermediate": 1, "advanced": 2}


def extract_user_features(user, activities, feedbacks):
    """
    Extract a feature dictionary for a single user based on
    their profile, activity history, and feedback.
    
    Args:
        user: User document from MongoDB
        activities: List of activity documents for this user
        feedbacks: List of feedback documents for this user
    
    Returns:
        dict: Feature dictionary with computed metrics
    """
    features = {}
    
    # ── Skill level (numeric) ──
    features["skill_level_numeric"] = DIFFICULTY_MAP.get(
        user.get("skill_level", "beginner"), 0
    )
    
    # ── Interest/skill text for TF-IDF ──
    skills_text = " ".join(user.get("skills", []))
    interests_text = " ".join(user.get("interests", []))
    goals_text = " ".join(user.get("learning_goals", []))
    features["profile_text"] = f"{skills_text} {interests_text} {goals_text}"
    
    # ── Activity-based features ──
    if activities:
        df = pd.DataFrame(activities)
        
        # Normalize timestamps to tz-naive for consistent comparison
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"]).apply(
                lambda x: x.replace(tzinfo=None) if hasattr(x, 'tzinfo') and x.tzinfo else x
            )
        
        # Average quiz score
        quiz_scores = df[df["quiz_score"].notna()]["quiz_score"]
        features["avg_quiz_score"] = float(quiz_scores.mean()) if len(quiz_scores) > 0 else 50.0
        
        # Total time spent
        features["total_time_minutes"] = float(df["time_spent_minutes"].sum())
        
        # Learning speed (actions per day)
        if "timestamp" in df.columns and len(df) > 1:
            time_range = (df["timestamp"].max() - df["timestamp"].min()).days + 1
            features["learning_speed"] = len(df) / max(time_range, 1)
        else:
            features["learning_speed"] = 1.0
        
        # Engagement score (weighted by recency)
        features["engagement_score"] = _compute_engagement(df)
        
        # Courses already interacted with
        features["interacted_course_ids"] = set(
            str(cid) for cid in df["course_id"].unique()
        )
        
        # Per-category quiz scores (to find weak areas)
        features["category_scores"] = {}  # Filled later with course data
    else:
        features["avg_quiz_score"] = 50.0
        features["total_time_minutes"] = 0.0
        features["learning_speed"] = 1.0
        features["engagement_score"] = 0.0
        features["interacted_course_ids"] = set()
        features["category_scores"] = {}
    
    # ── Feedback-based features ──
    if feedbacks:
        features["avg_rating"] = np.mean([f.get("rating", 3) for f in feedbacks])
        features["liked_course_ids"] = set(
            str(f["course_id"]) for f in feedbacks if f.get("liked", False)
        )
        features["disliked_course_ids"] = set(
            str(f["course_id"]) for f in feedbacks if not f.get("liked", True)
        )
    else:
        features["avg_rating"] = 3.0
        features["liked_course_ids"] = set()
        features["disliked_course_ids"] = set()
    
    return features


def compute_category_scores(user_features, activities, courses_lookup):
    """
    Compute per-category average quiz scores to identify weak areas.
    
    Args:
        user_features: Feature dict from extract_user_features
        activities: User's activity list
        courses_lookup: dict mapping course_id -> course document
    
    Returns:
        dict: category -> average quiz score
    """
    category_scores = {}
    category_counts = {}
    
    for act in activities:
        if act.get("quiz_score") is not None:
            course_id = str(act["course_id"])
            course = courses_lookup.get(course_id, {})
            category = course.get("category", "Unknown")
            
            if category not in category_scores:
                category_scores[category] = 0.0
                category_counts[category] = 0
            category_scores[category] += act["quiz_score"]
            category_counts[category] += 1
    
    # Compute averages
    for cat in category_scores:
        if category_counts[cat] > 0:
            category_scores[cat] /= category_counts[cat]
    
    return category_scores


def find_weak_categories(category_scores, threshold=65.0):
    """
    Identify categories where the user is performing below threshold.
    
    Args:
        category_scores: dict of category -> avg score
        threshold: Score below which a category is considered weak
    
    Returns:
        list: Category names where student is weak
    """
    if not category_scores:
        return []
    return [cat for cat, score in category_scores.items() if score < threshold]


def build_course_text_features(courses):
    """
    Build text representations of courses for TF-IDF vectorization.
    
    Args:
        courses: List of course documents
    
    Returns:
        list[str]: Text representation per course
    """
    texts = []
    for course in courses:
        tags = " ".join(course.get("tags", []))
        title = course.get("title", "")
        desc = course.get("description", "")
        category = course.get("category", "")
        modules = " ".join(course.get("modules", []))
        texts.append(f"{title} {desc} {tags} {category} {modules}")
    return texts


def build_tfidf_matrix(texts):
    """
    Build TF-IDF matrix from text features.
    
    Args:
        texts: List of text strings
    
    Returns:
        tuple: (tfidf_matrix, vectorizer)
    """
    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=500,
        ngram_range=(1, 2)
    )
    tfidf_matrix = vectorizer.fit_transform(texts)
    return tfidf_matrix, vectorizer


def _compute_engagement(activity_df):
    """
    Compute an engagement score based on activity frequency
    and recency weighting.
    
    More recent activities contribute more to the score.
    """
    if activity_df.empty:
        return 0.0
    
    from datetime import datetime
    now = datetime.utcnow()
    if "timestamp" in activity_df.columns:
        # Convert to plain datetime objects (tz-naive)
        ts = pd.to_datetime(activity_df["timestamp"]).apply(
            lambda x: x.replace(tzinfo=None) if hasattr(x, 'tzinfo') and x.tzinfo else x
        )
        # Recency weight: activities today = 1.0, 30 days ago = ~0.1
        days_ago = (now - ts).dt.days
        weights = np.exp(-0.07 * days_ago.values.astype(float))
        return float(weights.sum())
    
    return float(len(activity_df))
