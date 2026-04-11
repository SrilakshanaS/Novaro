"""
Configuration module for AI Smart Study backend.
Centralizes all application settings.
"""
import os
from datetime import timedelta


class Config:
    """Application configuration."""
    
    # Flask
    SECRET_KEY = os.environ.get("SECRET_KEY", "ai-smart-study-secret-key-change-in-production")
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() == "true"
    
    # MongoDB
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
    MONGO_DB_NAME = os.environ.get("MONGO_DB_NAME", "ai_smart_study")
    
    # JWT
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-super-secret-key-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # ML Engine
    CONTENT_WEIGHT = 0.6      # Weight for content-based filtering
    COLLAB_WEIGHT = 0.4       # Weight for collaborative filtering
    COLD_START_THRESHOLD = 5  # Min interactions before collaborative kicks in
    TOP_N_RECOMMENDATIONS = 8 # Number of courses to recommend
