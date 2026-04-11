"""
Content-Based Filtering Module.
Recommends courses based on similarity between user profile
and course features using TF-IDF and cosine similarity.
"""
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from models.feature_engineering import (
    build_course_text_features,
    build_tfidf_matrix,
    find_weak_categories,
    DIFFICULTY_MAP,
)


def content_based_recommend(user_features, courses, top_n=10):
    """
    Generate content-based recommendations for a user.
    
    Algorithm:
    1. Build TF-IDF vectors for all courses
    2. Build TF-IDF vector for user's profile
    3. Compute cosine similarity between user and each course
    4. Apply difficulty matching bonus/penalty
    5. Boost weak area courses
    6. Filter already-interacted and disliked courses
    7. Return ranked list with confidence scores
    
    Args:
        user_features: Feature dict from feature_engineering
        courses: List of all course documents
        top_n: Number of recommendations to return
    
    Returns:
        list[dict]: Ranked recommendations with course_id, score, reason
    """
    if not courses:
        return []
    
    # ── Build TF-IDF representations ──
    course_texts = build_course_text_features(courses)
    user_text = user_features.get("profile_text", "")
    
    # Combine user text with course texts for consistent vectorization
    all_texts = [user_text] + course_texts
    tfidf_matrix, _ = build_tfidf_matrix(all_texts)
    
    # User vector is first row, course vectors are the rest
    user_vector = tfidf_matrix[0:1]
    course_matrix = tfidf_matrix[1:]
    
    # ── Cosine similarity ──
    similarities = cosine_similarity(user_vector, course_matrix).flatten()
    
    # ── Difficulty matching ──
    user_level = user_features.get("skill_level_numeric", 0)
    difficulty_scores = np.array([
        _difficulty_bonus(course, user_level) for course in courses
    ])
    
    # ── Weak area boosting ──
    category_scores = user_features.get("category_scores", {})
    weak_cats = find_weak_categories(category_scores)
    weak_area_boost = np.array([
        0.15 if course.get("category") in weak_cats else 0.0
        for course in courses
    ])
    
    # ── Liked category boosting ──
    liked_ids = user_features.get("liked_course_ids", set())
    liked_categories = set()
    for course in courses:
        if str(course["_id"]) in liked_ids:
            liked_categories.add(course.get("category"))
    
    like_boost = np.array([
        0.1 if course.get("category") in liked_categories else 0.0
        for course in courses
    ])
    
    # ── Combine scores ──
    # Similarity (0-1) + difficulty bonus (-0.2 to +0.1) + weak boost (0 or 0.15) + like boost (0 or 0.1)
    final_scores = similarities + difficulty_scores + weak_area_boost + like_boost
    
    # Normalize to 0-1 range
    score_min = final_scores.min()
    score_max = final_scores.max()
    if score_max > score_min:
        final_scores = (final_scores - score_min) / (score_max - score_min)
    else:
        final_scores = np.ones_like(final_scores) * 0.5
    
    # ── Filter and rank ──
    interacted = user_features.get("interacted_course_ids", set())
    disliked = user_features.get("disliked_course_ids", set())
    
    recommendations = []
    for idx in np.argsort(final_scores)[::-1]:
        course_id = str(courses[idx]["_id"])
        
        # Skip already interacted or disliked courses
        if course_id in interacted or course_id in disliked:
            continue
        
        # Determine reason
        reason = _determine_reason(
            courses[idx], similarities[idx], weak_cats,
            liked_categories, user_level
        )
        
        recommendations.append({
            "course_id": course_id,
            "score": float(final_scores[idx]),
            "reason": reason
        })
        
        if len(recommendations) >= top_n:
            break
    
    return recommendations


def _difficulty_bonus(course, user_level):
    """
    Calculate a difficulty matching bonus.
    Same level = +0.1, one level away = 0, two levels = -0.2
    Also slightly favors the next level up (growth-oriented).
    """
    course_level = DIFFICULTY_MAP.get(course.get("difficulty", "beginner"), 0)
    diff = abs(course_level - user_level)
    
    if diff == 0:
        return 0.1   # Perfect match
    elif course_level == user_level + 1:
        return 0.05   # Slightly harder (growth)
    elif diff == 1:
        return 0.0    # One level away
    else:
        return -0.2   # Too far from skill level


def _determine_reason(course, similarity, weak_cats, liked_cats, user_level):
    """Generate a human-readable reason for the recommendation."""
    reasons = []
    
    if similarity > 0.3:
        reasons.append("Matches your interests")
    
    if course.get("category") in weak_cats:
        reasons.append("Strengthens a weak area")
    
    if course.get("category") in liked_cats:
        reasons.append("Similar to courses you liked")
    
    course_level = DIFFICULTY_MAP.get(course.get("difficulty", "beginner"), 0)
    if course_level == user_level + 1:
        reasons.append("Good next step for growth")
    elif course_level == user_level:
        reasons.append("Matches your skill level")
    
    if not reasons:
        reasons.append("Recommended based on your profile")
    
    return " · ".join(reasons)
