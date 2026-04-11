"""
Collaborative Filtering Module.
Recommends courses based on similar users' behavior
using matrix factorization (SVD) and KNN.
"""
import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import normalize


def collaborative_recommend(target_user_id, all_users, all_activities,
                            all_feedbacks, courses, top_n=10):
    """
    Generate collaborative filtering recommendations.
    
    Algorithm:
    1. Build user-item interaction matrix (activity counts + ratings)
    2. Apply TruncatedSVD for dimensionality reduction
    3. Use KNN to find similar users in latent space
    4. Aggregate courses from similar users that target hasn't seen
    5. Rank by weighted popularity among similar users
    
    Args:
        target_user_id: ObjectId string of the target user
        all_users: List of all user documents
        all_activities: List of all activity documents  
        all_feedbacks: List of all feedback documents
        courses: List of all course documents
        top_n: Number of recommendations to return
    
    Returns:
        list[dict]: Ranked recommendations with course_id, score, reason
    """
    if len(all_users) < 2 or len(all_activities) < 5:
        return []  # Not enough data for collaborative filtering
    
    # ── Build user-item interaction matrix ──
    user_ids = [str(u["_id"]) for u in all_users]
    course_ids = [str(c["_id"]) for c in courses]
    
    user_idx_map = {uid: idx for idx, uid in enumerate(user_ids)}
    course_idx_map = {cid: idx for idx, cid in enumerate(course_ids)}
    
    n_users = len(user_ids)
    n_courses = len(course_ids)
    
    # Initialize interaction matrix
    interaction_matrix = np.zeros((n_users, n_courses))
    
    # Fill with activity data (weighted by action type)
    action_weights = {"view": 1.0, "quiz": 2.0, "complete": 3.0}
    for act in all_activities:
        uid = str(act.get("user_id", ""))
        cid = str(act.get("course_id", ""))
        if uid in user_idx_map and cid in course_idx_map:
            weight = action_weights.get(act.get("action", "view"), 1.0)
            interaction_matrix[user_idx_map[uid]][course_idx_map[cid]] += weight
    
    # Add feedback ratings (scale 1-5 mapped to 0.5-2.5)
    for fb in all_feedbacks:
        uid = str(fb.get("user_id", ""))
        cid = str(fb.get("course_id", ""))
        if uid in user_idx_map and cid in course_idx_map:
            rating_weight = fb.get("rating", 3) / 2.0
            if fb.get("liked", False):
                rating_weight *= 1.2
            interaction_matrix[user_idx_map[uid]][course_idx_map[cid]] += rating_weight
    
    # ── SVD dimensionality reduction ──
    n_components = min(5, n_users - 1, n_courses - 1)
    if n_components < 1:
        return []
    
    svd = TruncatedSVD(n_components=n_components, random_state=42)
    try:
        user_latent = svd.fit_transform(interaction_matrix)
    except ValueError:
        return []  # Matrix too sparse
    
    # Normalize for cosine-like distance in latent space
    user_latent_norm = normalize(user_latent)
    
    # ── Find similar users via KNN ──
    if target_user_id not in user_idx_map:
        return []
    
    target_idx = user_idx_map[target_user_id]
    n_neighbors = min(4, n_users)
    
    knn = NearestNeighbors(n_neighbors=n_neighbors, metric="cosine")
    knn.fit(user_latent_norm)
    
    distances, indices = knn.kneighbors(
        user_latent_norm[target_idx:target_idx + 1]
    )
    
    # ── Aggregate courses from similar users ──
    target_interactions = set(
        course_ids[j] for j in range(n_courses)
        if interaction_matrix[target_idx][j] > 0
    )
    
    course_scores = {}
    for neighbor_rank, neighbor_idx in enumerate(indices[0]):
        if neighbor_idx == target_idx:
            continue
        
        # Weight by inverse distance (closer neighbors matter more)
        similarity = 1.0 - distances[0][neighbor_rank]
        if similarity <= 0:
            continue
        
        for j in range(n_courses):
            cid = course_ids[j]
            if cid in target_interactions:
                continue  # Skip courses user already interacted with
            
            if interaction_matrix[neighbor_idx][j] > 0:
                if cid not in course_scores:
                    course_scores[cid] = 0.0
                course_scores[cid] += interaction_matrix[neighbor_idx][j] * similarity
    
    if not course_scores:
        return []
    
    # ── Normalize scores to 0-1 ──
    max_score = max(course_scores.values())
    min_score = min(course_scores.values())
    score_range = max_score - min_score if max_score > min_score else 1.0
    
    recommendations = []
    for cid, score in sorted(course_scores.items(), key=lambda x: -x[1]):
        normalized_score = (score - min_score) / score_range
        recommendations.append({
            "course_id": cid,
            "score": float(normalized_score),
            "reason": "Popular among similar learners"
        })
        if len(recommendations) >= top_n:
            break
    
    return recommendations
