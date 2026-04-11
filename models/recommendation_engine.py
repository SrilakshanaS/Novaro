"""
Hybrid Recommendation Engine.
Combines content-based and collaborative filtering
with adaptive weighting based on user interaction history.
"""
import numpy as np
from models.content_based import content_based_recommend
from models.collaborative import collaborative_recommend
from models.feature_engineering import (
    extract_user_features,
    compute_category_scores,
    DIFFICULTY_MAP,
)
from backend.config import Config


def generate_recommendations(user, activities, feedbacks, all_users,
                              all_activities, all_feedbacks, courses):
    """
    Generate hybrid recommendations combining content-based
    and collaborative filtering.
    
    The system adapts weights based on data availability:
    - Cold start (< COLD_START_THRESHOLD interactions): Mostly content-based
    - Established user: Balanced hybrid
    
    Args:
        user: Target user document
        activities: Target user's activities
        feedbacks: Target user's feedbacks
        all_users: All user documents (for collaborative)
        all_activities: All activity documents (for collaborative)
        all_feedbacks: All feedback documents (for collaborative)
        courses: All course documents
    
    Returns:
        dict: {
            "recommended_courses": [...],
            "learning_path": [...],
            "confidence_avg": float
        }
    """
    user_id = str(user["_id"])
    top_n = Config.TOP_N_RECOMMENDATIONS
    
    # ── Extract features ──
    user_features = extract_user_features(user, activities, feedbacks)
    
    # Compute category scores for weak area detection
    courses_lookup = {str(c["_id"]): c for c in courses}
    category_scores = compute_category_scores(user_features, activities, courses_lookup)
    user_features["category_scores"] = category_scores
    
    # ── Determine weights (adaptive) ──
    n_interactions = len(activities)
    if n_interactions < Config.COLD_START_THRESHOLD:
        # Cold start: rely mostly on content
        content_weight = 0.85
        collab_weight = 0.15
    else:
        content_weight = Config.CONTENT_WEIGHT
        collab_weight = Config.COLLAB_WEIGHT
    
    # ── Get content-based recommendations ──
    content_recs = content_based_recommend(user_features, courses, top_n=top_n * 2)
    
    # ── Get collaborative recommendations ──
    collab_recs = collaborative_recommend(
        user_id, all_users, all_activities, all_feedbacks, courses, top_n=top_n * 2
    )
    
    # ── Merge recommendations ──
    merged = _merge_recommendations(
        content_recs, collab_recs,
        content_weight, collab_weight,
        top_n
    )
    
    # ── Generate learning path ──
    learning_path = _generate_learning_path(
        merged, courses_lookup, user_features
    )
    
    # ── Compute average confidence ──
    if merged:
        confidence_avg = np.mean([r["confidence"] for r in merged])
    else:
        confidence_avg = 0.0
    
    return {
        "recommended_courses": merged,
        "learning_path": learning_path,
        "confidence_avg": float(confidence_avg)
    }


def _merge_recommendations(content_recs, collab_recs, 
                            content_weight, collab_weight, top_n):
    """
    Merge and de-duplicate recommendations from both engines.
    Uses weighted score combination for courses appearing in both lists.
    """
    merged_scores = {}
    merged_reasons = {}
    
    # Add content-based scores
    for rec in content_recs:
        cid = rec["course_id"]
        merged_scores[cid] = content_weight * rec["score"]
        merged_reasons[cid] = rec["reason"]
    
    # Add/combine collaborative scores
    for rec in collab_recs:
        cid = rec["course_id"]
        if cid in merged_scores:
            merged_scores[cid] += collab_weight * rec["score"]
            merged_reasons[cid] += f" · {rec['reason']}"
        else:
            merged_scores[cid] = collab_weight * rec["score"]
            merged_reasons[cid] = rec["reason"]
    
    # Sort by merged score
    sorted_courses = sorted(merged_scores.items(), key=lambda x: -x[1])
    
    # Build final list
    recommendations = []
    for cid, score in sorted_courses[:top_n]:
        # Clamp confidence to [0, 1]
        confidence = min(max(score, 0.0), 1.0)
        recommendations.append({
            "course_id": cid,
            "confidence": float(confidence),
            "reason": merged_reasons.get(cid, "Personalized recommendation")
        })
    
    return recommendations


def _generate_learning_path(recommendations, courses_lookup, user_features):
    """
    Generate an ordered learning path from recommendations.
    Orders courses by: difficulty (ascending) → prerequisite logic → confidence.
    
    The path represents a suggested sequential order to maximize learning.
    """
    if not recommendations:
        return []
    
    user_level = user_features.get("skill_level_numeric", 0)
    
    # Build path items with sorting keys
    path_items = []
    for rec in recommendations:
        course = courses_lookup.get(rec["course_id"])
        if not course:
            continue
        
        difficulty = DIFFICULTY_MAP.get(course.get("difficulty", "beginner"), 0)
        
        # Sort key: prioritize courses at or slightly above user level,
        # then by confidence (higher = earlier in path)
        level_distance = abs(difficulty - user_level)
        sort_key = (difficulty, level_distance, -rec["confidence"])
        
        path_items.append({
            "course_id": rec["course_id"],
            "title": course.get("title", ""),
            "category": course.get("category", ""),
            "difficulty": course.get("difficulty", "beginner"),
            "duration_hours": course.get("duration_hours", 0),
            "confidence": rec["confidence"],
            "sort_key": sort_key
        })
    
    # Sort to create logical progression
    path_items.sort(key=lambda x: x["sort_key"])
    
    # Remove sort key from output
    for item in path_items:
        del item["sort_key"]
    
    return path_items
