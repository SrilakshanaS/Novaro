"""
AI Smart Study — Demo Data Seeder
═══════════════════════════════════
Populates MongoDB with:
 • 30 realistic courses (inspired by Coursera/Udemy catalog data from Kaggle)
 • 6 demo user accounts with varied profiles
 • 200+ simulated activity events (views, quizzes, completions)
 • Feedback/ratings per user
 • Pre-filled onboarding assessment results

This gives the ML recommendation engine enough data for
collaborative + content-based filtering to work properly.

Usage:
    python -m backend.seed_demo

Demo Accounts (all passwords = "demo1234"):
    ┌──────────────────────────────────────────────────┐
    │  demo_arya@study.ai     — beginner, science      │
    │  demo_priya@study.ai    — intermediate, cs        │
    │  demo_rahul@study.ai    — beginner, math          │
    │  demo_neha@study.ai     — advanced, data-science  │
    │  demo_sam@study.ai      — intermediate, web-dev   │
    │  demo_zara@study.ai     — beginner, english        │
    └──────────────────────────────────────────────────┘
"""

import sys
import os
import random
from datetime import datetime, timedelta

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bcrypt
from bson import ObjectId
from backend.database.db import get_db


# ═══════════════════════════════════════════════════════
#  COURSE CATALOG (inspired by Kaggle Coursera/Udemy datasets)
# ═══════════════════════════════════════════════════════

COURSES = [
    # ── Programming ──
    {
        "title": "Python for Everybody",
        "description": "Learn to program and analyze data with Python. Covers variables, loops, functions, data structures, and web scraping.",
        "category": "Programming",
        "tags": ["python", "programming", "beginner", "data-structures"],
        "difficulty": "beginner",
        "duration_hours": 20,
        "modules": ["Variables & Types", "Control Flow", "Functions", "Data Structures", "File I/O", "Web Scraping"],
        "resources": ["textbook", "video-lectures", "coding-exercises"]
    },
    {
        "title": "Java Programming Masterclass",
        "description": "Complete Java programming from basics to advanced OOP concepts, design patterns, and multithreading.",
        "category": "Programming",
        "tags": ["java", "oop", "programming", "design-patterns"],
        "difficulty": "intermediate",
        "duration_hours": 40,
        "modules": ["Java Basics", "OOP Principles", "Collections", "Exception Handling", "Multithreading", "Design Patterns"],
        "resources": ["video-lectures", "projects", "quizzes"]
    },
    {
        "title": "Advanced Algorithms & Data Structures",
        "description": "Master graph algorithms, dynamic programming, advanced trees, and competitive programming techniques.",
        "category": "Programming",
        "tags": ["algorithms", "data-structures", "competitive-programming", "graphs"],
        "difficulty": "advanced",
        "duration_hours": 35,
        "modules": ["Graph Algorithms", "Dynamic Programming", "Segment Trees", "Network Flow", "String Algorithms"],
        "resources": ["problem-sets", "video-lectures", "contest-archives"]
    },
    # ── Web Development ──
    {
        "title": "HTML, CSS & JavaScript for Beginners",
        "description": "Build your first websites from scratch. Learn HTML structure, CSS styling, and JavaScript interactivity.",
        "category": "Web Development",
        "tags": ["html", "css", "javascript", "web-dev", "frontend"],
        "difficulty": "beginner",
        "duration_hours": 25,
        "modules": ["HTML Fundamentals", "CSS Layouts", "JavaScript Basics", "DOM Manipulation", "Responsive Design", "Mini Projects"],
        "resources": ["coding-exercises", "video-lectures", "projects"]
    },
    {
        "title": "React.js — The Complete Guide",
        "description": "Build modern single-page applications with React, hooks, context API, Redux, and React Router.",
        "category": "Web Development",
        "tags": ["react", "javascript", "frontend", "spa", "hooks"],
        "difficulty": "intermediate",
        "duration_hours": 30,
        "modules": ["JSX & Components", "Props & State", "Hooks", "Context API", "Redux", "React Router", "Testing"],
        "resources": ["video-lectures", "projects", "quizzes"]
    },
    {
        "title": "Full-Stack Web Development with Node.js",
        "description": "Build complete web applications with Node.js, Express, MongoDB, and deploy to cloud platforms.",
        "category": "Web Development",
        "tags": ["nodejs", "express", "mongodb", "fullstack", "api"],
        "difficulty": "intermediate",
        "duration_hours": 45,
        "modules": ["Node.js Basics", "Express Framework", "REST APIs", "MongoDB & Mongoose", "Authentication", "Deployment"],
        "resources": ["projects", "video-lectures", "documentation"]
    },
    # ── Data Science & ML ──
    {
        "title": "Introduction to Data Science",
        "description": "Learn the foundations of data science: data cleaning, visualization, statistical analysis with Python.",
        "category": "Data Science",
        "tags": ["data-science", "python", "pandas", "visualization", "statistics"],
        "difficulty": "beginner",
        "duration_hours": 20,
        "modules": ["What is Data Science?", "Pandas & NumPy", "Data Cleaning", "Matplotlib & Seaborn", "Basic Statistics"],
        "resources": ["jupyter-notebooks", "datasets", "video-lectures"]
    },
    {
        "title": "Machine Learning with Scikit-Learn",
        "description": "Hands-on machine learning: regression, classification, clustering, model evaluation, and feature engineering.",
        "category": "Data Science",
        "tags": ["machine-learning", "scikit-learn", "python", "classification", "regression"],
        "difficulty": "intermediate",
        "duration_hours": 35,
        "modules": ["ML Fundamentals", "Linear Regression", "Classification", "Decision Trees", "Clustering", "Model Evaluation"],
        "resources": ["jupyter-notebooks", "kaggle-datasets", "video-lectures"]
    },
    {
        "title": "Deep Learning with TensorFlow & Keras",
        "description": "Build neural networks for image recognition, NLP, and generative AI using TensorFlow 2.x and Keras.",
        "category": "Data Science",
        "tags": ["deep-learning", "tensorflow", "keras", "neural-networks", "ai"],
        "difficulty": "advanced",
        "duration_hours": 40,
        "modules": ["Neural Network Basics", "CNNs", "RNNs & LSTMs", "Transfer Learning", "GANs", "Model Deployment"],
        "resources": ["jupyter-notebooks", "gpu-labs", "research-papers"]
    },
    {
        "title": "Natural Language Processing Specialization",
        "description": "Text processing, sentiment analysis, named entity recognition, transformers, and chatbot development.",
        "category": "Data Science",
        "tags": ["nlp", "text-mining", "transformers", "bert", "python"],
        "difficulty": "advanced",
        "duration_hours": 30,
        "modules": ["Text Preprocessing", "Bag of Words & TF-IDF", "Word Embeddings", "RNNs for NLP", "Transformers", "BERT"],
        "resources": ["jupyter-notebooks", "datasets", "research-papers"]
    },
    # ── Mathematics ──
    {
        "title": "Mathematics for Machine Learning",
        "description": "Linear algebra, calculus, probability, and statistics — the mathematical foundations for ML and AI.",
        "category": "Mathematics",
        "tags": ["math", "linear-algebra", "calculus", "probability", "statistics"],
        "difficulty": "intermediate",
        "duration_hours": 25,
        "modules": ["Linear Algebra", "Multivariate Calculus", "Probability Theory", "Distributions", "Bayesian Statistics"],
        "resources": ["textbook", "problem-sets", "video-lectures"]
    },
    {
        "title": "Basic Mathematics & Arithmetic",
        "description": "Strengthen your foundation in numbers, fractions, decimals, percentages, and basic algebra.",
        "category": "Mathematics",
        "tags": ["math", "arithmetic", "algebra", "fractions", "beginner"],
        "difficulty": "beginner",
        "duration_hours": 15,
        "modules": ["Number Systems", "Fractions & Decimals", "Percentages", "Basic Algebra", "Geometry Basics"],
        "resources": ["worksheets", "video-lectures", "practice-tests"]
    },
    {
        "title": "Discrete Mathematics for CS",
        "description": "Logic, sets, combinatorics, graph theory, and number theory for computer science students.",
        "category": "Mathematics",
        "tags": ["discrete-math", "logic", "combinatorics", "graph-theory", "cs"],
        "difficulty": "intermediate",
        "duration_hours": 20,
        "modules": ["Logic & Proofs", "Sets & Relations", "Combinatorics", "Graph Theory", "Number Theory"],
        "resources": ["textbook", "problem-sets", "video-lectures"]
    },
    # ── Science ──
    {
        "title": "Physics: Mechanics & Thermodynamics",
        "description": "Newtonian mechanics, energy, momentum, heat transfer, and thermodynamic laws with experiments.",
        "category": "Science",
        "tags": ["physics", "mechanics", "thermodynamics", "energy", "forces"],
        "difficulty": "intermediate",
        "duration_hours": 30,
        "modules": ["Kinematics", "Newton's Laws", "Energy & Work", "Momentum", "Heat & Temperature", "Thermodynamic Laws"],
        "resources": ["lab-simulations", "video-lectures", "problem-sets"]
    },
    {
        "title": "Introduction to Biology",
        "description": "Cell biology, genetics, evolution, ecology, and human anatomy for beginners.",
        "category": "Science",
        "tags": ["biology", "cells", "genetics", "evolution", "ecology"],
        "difficulty": "beginner",
        "duration_hours": 18,
        "modules": ["Cell Structure", "DNA & Genetics", "Evolution", "Ecology", "Human Body Systems"],
        "resources": ["diagrams", "video-lectures", "quizzes"]
    },
    {
        "title": "Chemistry: From Atoms to Reactions",
        "description": "Atomic structure, periodic table, chemical bonding, reactions, and stoichiometry.",
        "category": "Science",
        "tags": ["chemistry", "atoms", "reactions", "bonding", "periodic-table"],
        "difficulty": "beginner",
        "duration_hours": 22,
        "modules": ["Atomic Structure", "Periodic Table", "Chemical Bonding", "Chemical Reactions", "Stoichiometry"],
        "resources": ["lab-videos", "video-lectures", "practice-problems"]
    },
    # ── English / Language ──
    {
        "title": "English Grammar Mastery",
        "description": "Tenses, parts of speech, sentence structure, punctuation, and common mistakes in English.",
        "category": "English",
        "tags": ["english", "grammar", "writing", "language", "communication"],
        "difficulty": "beginner",
        "duration_hours": 12,
        "modules": ["Parts of Speech", "Tenses", "Sentence Structure", "Punctuation", "Common Errors"],
        "resources": ["worksheets", "video-lectures", "quizzes"]
    },
    {
        "title": "Academic Writing & Essay Skills",
        "description": "Learn to write persuasive essays, research papers, and academic reports with proper citations.",
        "category": "English",
        "tags": ["writing", "essays", "academic", "english", "research"],
        "difficulty": "intermediate",
        "duration_hours": 15,
        "modules": ["Essay Structure", "Thesis Development", "Evidence & Citations", "Editing & Revision", "Research Methods"],
        "resources": ["sample-essays", "video-lectures", "peer-review"]
    },
    # ── General Knowledge ──
    {
        "title": "World History: Ancient to Modern",
        "description": "Journey through civilizations: from Mesopotamia and Egypt to the World Wars and modern geopolitics.",
        "category": "General Knowledge",
        "tags": ["history", "world-history", "civilizations", "politics"],
        "difficulty": "beginner",
        "duration_hours": 20,
        "modules": ["Ancient Civilizations", "Medieval Period", "Renaissance", "Industrial Revolution", "World Wars", "Modern Era"],
        "resources": ["documentaries", "video-lectures", "maps"]
    },
    {
        "title": "Geography & Environment",
        "description": "Physical and human geography, climate systems, ecosystems, and environmental sustainability.",
        "category": "General Knowledge",
        "tags": ["geography", "environment", "climate", "ecosystems", "maps"],
        "difficulty": "beginner",
        "duration_hours": 14,
        "modules": ["Earth's Structure", "Climate & Weather", "Ecosystems", "Human Geography", "Sustainability"],
        "resources": ["maps", "video-lectures", "case-studies"]
    },
    # ── More filler courses for collaborative filtering ──
    {
        "title": "SQL for Data Analysis",
        "description": "Write SQL queries to extract, filter, aggregate, and join data from relational databases.",
        "category": "Data Science",
        "tags": ["sql", "databases", "data-analysis", "queries"],
        "difficulty": "beginner",
        "duration_hours": 12,
        "modules": ["SELECT Queries", "Filtering & Sorting", "Joins", "Aggregation", "Subqueries"],
        "resources": ["interactive-exercises", "video-lectures", "datasets"]
    },
    {
        "title": "Statistics & Probability Fundamentals",
        "description": "Descriptive statistics, probability distributions, hypothesis testing, and confidence intervals.",
        "category": "Mathematics",
        "tags": ["statistics", "probability", "hypothesis-testing", "math"],
        "difficulty": "beginner",
        "duration_hours": 18,
        "modules": ["Descriptive Stats", "Probability Rules", "Distributions", "Hypothesis Testing", "Confidence Intervals"],
        "resources": ["worksheets", "video-lectures", "R-scripts"]
    },
    {
        "title": "Cloud Computing with AWS",
        "description": "Core AWS services: EC2, S3, Lambda, RDS, and building cloud-native architectures.",
        "category": "Programming",
        "tags": ["aws", "cloud", "devops", "infrastructure", "deployment"],
        "difficulty": "intermediate",
        "duration_hours": 28,
        "modules": ["AWS Fundamentals", "EC2 & Networking", "S3 & Storage", "Lambda & Serverless", "RDS & Databases", "Security"],
        "resources": ["hands-on-labs", "video-lectures", "certification-prep"]
    },
    {
        "title": "Cybersecurity Fundamentals",
        "description": "Network security, cryptography, ethical hacking basics, and security best practices.",
        "category": "Programming",
        "tags": ["cybersecurity", "networking", "cryptography", "ethical-hacking"],
        "difficulty": "intermediate",
        "duration_hours": 22,
        "modules": ["Security Principles", "Network Security", "Cryptography", "Web Security", "Ethical Hacking"],
        "resources": ["labs", "video-lectures", "tools"]
    },
    {
        "title": "Data Visualization with Tableau",
        "description": "Create dashboards and interactive visualizations to communicate data insights effectively.",
        "category": "Data Science",
        "tags": ["tableau", "visualization", "dashboards", "analytics"],
        "difficulty": "beginner",
        "duration_hours": 14,
        "modules": ["Tableau Interface", "Chart Types", "Calculated Fields", "Dashboards", "Storytelling with Data"],
        "resources": ["datasets", "video-lectures", "projects"]
    },
    {
        "title": "Mobile App Development with Flutter",
        "description": "Build cross-platform iOS and Android apps using Flutter and Dart programming language.",
        "category": "Web Development",
        "tags": ["flutter", "dart", "mobile", "cross-platform", "apps"],
        "difficulty": "intermediate",
        "duration_hours": 30,
        "modules": ["Dart Language", "Flutter Widgets", "State Management", "Navigation", "APIs & HTTP", "App Deployment"],
        "resources": ["projects", "video-lectures", "documentation"]
    },
    {
        "title": "Physics: Electricity & Magnetism",
        "description": "Electric fields, circuits, magnetic forces, electromagnetic induction, and Maxwell's equations.",
        "category": "Science",
        "tags": ["physics", "electricity", "magnetism", "circuits", "electromagnetic"],
        "difficulty": "intermediate",
        "duration_hours": 25,
        "modules": ["Electric Charge", "Circuits", "Magnetic Fields", "Electromagnetic Induction", "AC Circuits"],
        "resources": ["lab-simulations", "problem-sets", "video-lectures"]
    },
    {
        "title": "Creative Writing Workshop",
        "description": "Develop storytelling skills, character building, plot structure, and various writing styles.",
        "category": "English",
        "tags": ["creative-writing", "storytelling", "fiction", "english"],
        "difficulty": "beginner",
        "duration_hours": 10,
        "modules": ["Story Elements", "Character Development", "Plot Structure", "Dialogue", "Editing & Polish"],
        "resources": ["writing-prompts", "peer-review", "sample-stories"]
    },
    {
        "title": "R Programming for Statistics",
        "description": "Statistical computing with R: data manipulation, visualization, and statistical modeling.",
        "category": "Data Science",
        "tags": ["r-programming", "statistics", "data-analysis", "ggplot"],
        "difficulty": "intermediate",
        "duration_hours": 20,
        "modules": ["R Basics", "Data Frames", "ggplot2", "Statistical Tests", "Linear Models", "Reporting"],
        "resources": ["R-scripts", "datasets", "video-lectures"]
    },
    {
        "title": "Current Affairs & Global Issues",
        "description": "Analysis of current geopolitical events, economics, technology trends, and social movements.",
        "category": "General Knowledge",
        "tags": ["current-affairs", "geopolitics", "economics", "global"],
        "difficulty": "beginner",
        "duration_hours": 8,
        "modules": ["Global Politics", "Economics Today", "Technology Trends", "Climate & Environment", "Social Issues"],
        "resources": ["news-digest", "video-lectures", "discussion-forums"]
    },
]


# ═══════════════════════════════════════════════════════
#  DEMO USER PROFILES
# ═══════════════════════════════════════════════════════

DEMO_PASSWORD = "demo1234"

DEMO_USERS = [
    {
        "name": "Arya Sharma",
        "email": "demo_arya@study.ai",
        "skill_level": "beginner",
        "skills": ["biology", "physics"],
        "interests": ["science", "environment", "space"],
        "learning_goals": ["Understand physics fundamentals", "Prepare for science exams"],
        "psych_risk": "healthy",
        "psych_score": 4,
        "subject_assessments": [
            {"subject_id": "science", "subject_name": "Science", "score": 4, "total": 5, "level": "strong"},
            {"subject_id": "mathematics", "subject_name": "Mathematics", "score": 2, "total": 5, "level": "average"},
            {"subject_id": "english", "subject_name": "English Language", "score": 3, "total": 5, "level": "average"},
        ],
        "preferred_categories": ["Science", "Mathematics", "General Knowledge"],
    },
    {
        "name": "Priya Patel",
        "email": "demo_priya@study.ai",
        "skill_level": "intermediate",
        "skills": ["python", "java", "html", "css"],
        "interests": ["web-dev", "programming", "mobile-apps"],
        "learning_goals": ["Become a full-stack developer", "Learn React and Node.js"],
        "psych_risk": "healthy",
        "psych_score": 3,
        "subject_assessments": [
            {"subject_id": "mathematics", "subject_name": "Mathematics", "score": 4, "total": 5, "level": "strong"},
            {"subject_id": "logical_reasoning", "subject_name": "Logical Reasoning", "score": 5, "total": 5, "level": "strong"},
            {"subject_id": "english", "subject_name": "English Language", "score": 3, "total": 5, "level": "average"},
        ],
        "preferred_categories": ["Programming", "Web Development"],
    },
    {
        "name": "Rahul Gupta",
        "email": "demo_rahul@study.ai",
        "skill_level": "beginner",
        "skills": ["arithmetic", "basic-algebra"],
        "interests": ["math", "statistics", "puzzles"],
        "learning_goals": ["Improve math skills", "Learn statistics for data science"],
        "psych_risk": "needs_attention",
        "psych_score": 10,
        "subject_assessments": [
            {"subject_id": "mathematics", "subject_name": "Mathematics", "score": 2, "total": 5, "level": "average"},
            {"subject_id": "logical_reasoning", "subject_name": "Logical Reasoning", "score": 3, "total": 5, "level": "average"},
        ],
        "preferred_categories": ["Mathematics", "Data Science"],
    },
    {
        "name": "Neha Verma",
        "email": "demo_neha@study.ai",
        "skill_level": "advanced",
        "skills": ["python", "machine-learning", "tensorflow", "sql", "statistics"],
        "interests": ["data-science", "ai", "deep-learning", "nlp"],
        "learning_goals": ["Master deep learning", "Publish ML research", "Build AI products"],
        "psych_risk": "healthy",
        "psych_score": 2,
        "subject_assessments": [
            {"subject_id": "mathematics", "subject_name": "Mathematics", "score": 5, "total": 5, "level": "strong"},
            {"subject_id": "logical_reasoning", "subject_name": "Logical Reasoning", "score": 5, "total": 5, "level": "strong"},
            {"subject_id": "science", "subject_name": "Science", "score": 4, "total": 5, "level": "strong"},
        ],
        "preferred_categories": ["Data Science", "Mathematics", "Programming"],
    },
    {
        "name": "Sam Wilson",
        "email": "demo_sam@study.ai",
        "skill_level": "intermediate",
        "skills": ["html", "css", "javascript", "react"],
        "interests": ["web-dev", "ui-design", "cloud"],
        "learning_goals": ["Learn cloud deployment", "Master React ecosystem"],
        "psych_risk": "healthy",
        "psych_score": 5,
        "subject_assessments": [
            {"subject_id": "logical_reasoning", "subject_name": "Logical Reasoning", "score": 4, "total": 5, "level": "strong"},
            {"subject_id": "english", "subject_name": "English Language", "score": 4, "total": 5, "level": "strong"},
            {"subject_id": "general_knowledge", "subject_name": "General Knowledge", "score": 3, "total": 5, "level": "average"},
        ],
        "preferred_categories": ["Web Development", "Programming"],
    },
    {
        "name": "Zara Khan",
        "email": "demo_zara@study.ai",
        "skill_level": "beginner",
        "skills": ["reading", "writing"],
        "interests": ["english", "creative-writing", "history", "geography"],
        "learning_goals": ["Improve English proficiency", "Learn world history"],
        "psych_risk": "needs_attention",
        "psych_score": 9,
        "subject_assessments": [
            {"subject_id": "english", "subject_name": "English Language", "score": 4, "total": 5, "level": "strong"},
            {"subject_id": "general_knowledge", "subject_name": "General Knowledge", "score": 4, "total": 5, "level": "strong"},
            {"subject_id": "mathematics", "subject_name": "Mathematics", "score": 1, "total": 5, "level": "weak"},
        ],
        "preferred_categories": ["English", "General Knowledge", "Science"],
    },
]


# ═══════════════════════════════════════════════════════
#  SEED FUNCTIONS
# ═══════════════════════════════════════════════════════

def hash_password(plain):
    return bcrypt.hashpw(plain.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def seed_courses(db):
    """Insert all courses into the database. Returns list of inserted docs."""
    print("  📚 Inserting 30 courses...")
    # Drop existing courses
    db.courses.drop()
    
    course_docs = []
    for c in COURSES:
        doc = {**c, "created_at": datetime.utcnow()}
        result = db.courses.insert_one(doc)
        doc["_id"] = result.inserted_id
        course_docs.append(doc)
    
    print(f"     ✅ Inserted {len(course_docs)} courses")
    return course_docs


def seed_users(db):
    """Insert demo user accounts. Returns list of (user_doc, profile_meta)."""
    print("  👥 Creating 6 demo accounts...")
    
    pwd_hash = hash_password(DEMO_PASSWORD)
    now = datetime.utcnow()
    user_docs = []
    
    for profile in DEMO_USERS:
        # Remove existing user with same email
        db.users.delete_many({"email": profile["email"]})
        
        psych_assessment = {
            "score": profile["psych_score"],
            "max_score": 20,
            "risk_level": profile["psych_risk"],
            "category_scores": {
                "emotional": random.randint(0, 2),
                "anxiety": random.randint(0, 2),
                "focus": random.randint(0, 2),
                "social": random.randint(0, 2),
                "energy": random.randint(0, 2),
                "emotional_regulation": random.randint(0, 2),
                "self_efficacy": random.randint(0, 2),
                "sleep": random.randint(0, 2),
                "social_connection": random.randint(0, 2),
                "motivation": random.randint(0, 2),
            },
            "responses": [],
            "completed_at": now
        }
        
        subj_assessments = []
        for sa in profile["subject_assessments"]:
            subj_assessments.append({**sa, "completed_at": now})
        
        user_doc = {
            "name": profile["name"],
            "email": profile["email"],
            "password_hash": pwd_hash,
            "skills": profile["skills"],
            "interests": profile["interests"],
            "learning_goals": profile["learning_goals"],
            "skill_level": profile["skill_level"],
            "psychological_assessment": psych_assessment,
            "subject_assessments": subj_assessments,
            "onboarding_completed": True,
            "created_at": now - timedelta(days=random.randint(15, 60)),
        }
        
        result = db.users.insert_one(user_doc)
        user_doc["_id"] = result.inserted_id
        user_docs.append((user_doc, profile))
        print(f"     ✅ {profile['name']} ({profile['email']})")
    
    return user_docs


def seed_activities(db, user_docs, course_docs):
    """
    Generate realistic activity data for each demo user.
    Each user gets 30-60 activity events spread across courses
    in their preferred categories.
    """
    print("  📊 Generating activity data...")
    
    # Clear existing demo-user activities
    demo_user_ids = [u["_id"] for u, _ in user_docs]
    db.user_activity.delete_many({"user_id": {"$in": demo_user_ids}})
    
    # Organize courses by category
    cat_courses = {}
    for c in course_docs:
        cat = c["category"]
        if cat not in cat_courses:
            cat_courses[cat] = []
        cat_courses[cat].append(c)
    
    total_activities = 0
    now = datetime.utcnow()
    
    for user_doc, profile in user_docs:
        user_id = user_doc["_id"]
        preferred = profile["preferred_categories"]
        
        # Select courses this user would interact with
        user_courses = []
        for cat in preferred:
            if cat in cat_courses:
                user_courses.extend(cat_courses[cat])
        
        # Also add a few random courses from other categories
        other_courses = [c for c in course_docs if c["category"] not in preferred]
        user_courses.extend(random.sample(other_courses, min(3, len(other_courses))))
        
        # Remove duplicates
        seen = set()
        unique_courses = []
        for c in user_courses:
            cid = str(c["_id"])
            if cid not in seen:
                seen.add(cid)
                unique_courses.append(c)
        
        # Generate activities
        n_activities = random.randint(30, 55)
        activities = []
        
        for i in range(n_activities):
            course = random.choice(unique_courses)
            days_ago = random.randint(0, 45)
            
            # Weighted action selection: more views than quizzes/completions
            action = random.choices(
                ["view", "quiz", "complete"],
                weights=[0.5, 0.3, 0.2]
            )[0]
            
            # Quiz scores vary by skill level
            quiz_score = None
            if action == "quiz":
                base = {"beginner": 45, "intermediate": 60, "advanced": 75}
                base_score = base.get(profile["skill_level"], 50)
                quiz_score = min(100, max(10, base_score + random.randint(-20, 30)))
            
            time_spent = random.randint(5, 90) if action != "view" else random.randint(2, 30)
            
            activity = {
                "user_id": user_id,
                "course_id": course["_id"],
                "action": action,
                "time_spent_minutes": time_spent,
                "quiz_score": quiz_score,
                "timestamp": now - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))
            }
            activities.append(activity)
        
        if activities:
            db.user_activity.insert_many(activities)
            total_activities += len(activities)
    
    print(f"     ✅ Generated {total_activities} activity events")


def seed_feedback(db, user_docs, course_docs):
    """Generate feedback/ratings for courses each user interacted with."""
    print("  ⭐ Generating feedback & ratings...")
    
    demo_user_ids = [u["_id"] for u, _ in user_docs]
    db.feedback.delete_many({"user_id": {"$in": demo_user_ids}})
    
    cat_courses = {}
    for c in course_docs:
        cat = c["category"]
        if cat not in cat_courses:
            cat_courses[cat] = []
        cat_courses[cat].append(c)
    
    total_feedback = 0
    now = datetime.utcnow()
    
    for user_doc, profile in user_docs:
        user_id = user_doc["_id"]
        preferred = profile["preferred_categories"]
        
        # Get courses user would have feedback on
        feedback_courses = []
        for cat in preferred:
            if cat in cat_courses:
                feedback_courses.extend(cat_courses[cat])
        
        # Rate 60-80% of their preferred courses
        n_feedback = int(len(feedback_courses) * random.uniform(0.6, 0.8))
        sample_courses = random.sample(feedback_courses, min(n_feedback, len(feedback_courses)))
        
        for course in sample_courses:
            # Higher ratings for preferred categories
            is_preferred = course["category"] in preferred
            if is_preferred:
                rating = random.choices([3, 4, 5], weights=[0.15, 0.35, 0.50])[0]
            else:
                rating = random.choices([2, 3, 4], weights=[0.3, 0.4, 0.3])[0]
            
            feedback_doc = {
                "user_id": user_id,
                "course_id": course["_id"],
                "rating": rating,
                "liked": rating >= 4,
                "comment": _random_comment(rating),
                "timestamp": now - timedelta(days=random.randint(0, 30))
            }
            db.feedback.insert_one(feedback_doc)
            total_feedback += 1
    
    print(f"     ✅ Generated {total_feedback} feedback entries")


def _random_comment(rating):
    """Generate a sample comment based on rating."""
    positive = [
        "Great course, very well structured!",
        "Loved the practical exercises.",
        "Excellent explanations, easy to follow.",
        "Highly recommended for beginners!",
        "The quizzes really helped solidify concepts.",
        "Best course I've taken on this topic.",
    ]
    neutral = [
        "Decent course, covers the basics.",
        "Good content but could use more examples.",
        "Average difficulty, learned a few things.",
        "Okay, but I expected more depth.",
    ]
    negative = [
        "Found it a bit too fast-paced.",
        "Needed more practical exercises.",
        "Content was a bit outdated.",
    ]
    
    if rating >= 4:
        return random.choice(positive)
    elif rating >= 3:
        return random.choice(neutral)
    else:
        return random.choice(negative)


# ═══════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════

def main():
    print("\n╔══════════════════════════════════════════════════╗")
    print("║  🧠 AI Smart Study — Demo Data Seeder           ║")
    print("╚══════════════════════════════════════════════════╝\n")
    
    db = get_db()
    print(f"  🔗 Connected to MongoDB: {db.name}\n")
    
    # 1. Seed courses
    course_docs = seed_courses(db)
    
    # 2. Seed users
    user_docs = seed_users(db)
    
    # 3. Seed activities
    seed_activities(db, user_docs, course_docs)
    
    # 4. Seed feedback
    seed_feedback(db, user_docs, course_docs)
    
    # Summary
    print("\n" + "═" * 52)
    print("  ✅ SEEDING COMPLETE!")
    print("═" * 52)
    print(f"  📚 Courses:    {db.courses.count_documents({})}")
    print(f"  👥 Users:      {db.users.count_documents({})}")
    print(f"  📊 Activities: {db.user_activity.count_documents({})}")
    print(f"  ⭐ Feedback:   {db.feedback.count_documents({})}")
    print()
    print("  📋 Demo Accounts (password for all: demo1234)")
    print("  ─────────────────────────────────────────────")
    for _, profile in user_docs:
        risk = profile['psych_risk']
        icon = "😊" if risk == "healthy" else "🤔"
        print(f"  {icon} {profile['email']:30s} | {profile['skill_level']:12s} | {', '.join(profile['preferred_categories'])}")
    print()


if __name__ == "__main__":
    main()
