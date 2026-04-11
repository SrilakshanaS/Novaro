"""
Database seed script.
Populates the database with sample courses, users, and activity data
so the system can be tested immediately.
"""
import sys
import os

# Fix Windows console encoding for emoji/unicode
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Add parent directories to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from datetime import datetime, timedelta
import random
import bcrypt
from pymongo import MongoClient
from backend.config import Config


def get_seed_db():
    """Get database connection for seeding."""
    client = MongoClient(Config.MONGO_URI)
    return client, client[Config.MONGO_DB_NAME]


# ─────────────────────────────────────────────
# SAMPLE COURSES (30 courses across 5 categories)
# ─────────────────────────────────────────────
COURSES = [
    # Programming (6)
    {"title": "Python Fundamentals", "description": "Learn Python from scratch. Variables, loops, functions, and OOP concepts for absolute beginners.", "category": "Programming", "tags": ["python", "beginner", "oop", "fundamentals"], "difficulty": "beginner", "duration_hours": 20, "modules": ["Variables & Data Types", "Control Flow", "Functions", "OOP Basics", "File I/O", "Error Handling"], "resources": [{"type": "video", "title": "Python Crash Course"}, {"type": "article", "title": "Python Official Tutorial"}, {"type": "exercise", "title": "100 Python Exercises"}]},
    {"title": "Advanced Python Programming", "description": "Master advanced Python topics including decorators, generators, metaclasses, and concurrency.", "category": "Programming", "tags": ["python", "advanced", "decorators", "concurrency"], "difficulty": "advanced", "duration_hours": 30, "modules": ["Decorators & Closures", "Generators & Iterators", "Metaclasses", "Async Programming", "Memory Management", "Design Patterns"], "resources": [{"type": "video", "title": "Advanced Python Deep Dive"}, {"type": "book", "title": "Fluent Python"}]},
    {"title": "JavaScript Essentials", "description": "Complete JavaScript course covering ES6+, DOM manipulation, events, and async programming.", "category": "Programming", "tags": ["javascript", "web", "es6", "dom"], "difficulty": "beginner", "duration_hours": 25, "modules": ["JS Basics", "DOM Manipulation", "Events", "ES6+ Features", "Promises & Async", "Modules"], "resources": [{"type": "video", "title": "JS Bootcamp"}, {"type": "exercise", "title": "JS Challenges"}]},
    {"title": "Full-Stack Web Development", "description": "Build complete web applications with HTML, CSS, JavaScript, Node.js, and databases.", "category": "Programming", "tags": ["web", "fullstack", "nodejs", "html", "css"], "difficulty": "intermediate", "duration_hours": 60, "modules": ["HTML5 & CSS3", "JavaScript Advanced", "Node.js & Express", "REST APIs", "Database Integration", "Deployment"], "resources": [{"type": "video", "title": "Full Stack Open"}, {"type": "project", "title": "Build a Social Media App"}]},
    {"title": "Data Structures & Algorithms", "description": "Master essential data structures and algorithms for coding interviews and software engineering.", "category": "Programming", "tags": ["algorithms", "data-structures", "interview", "problem-solving"], "difficulty": "intermediate", "duration_hours": 40, "modules": ["Arrays & Strings", "Linked Lists", "Trees & Graphs", "Sorting & Searching", "Dynamic Programming", "System Design Basics"], "resources": [{"type": "exercise", "title": "LeetCode Problem Set"}, {"type": "book", "title": "CLRS Algorithms"}]},
    {"title": "Go Programming Language", "description": "Learn Go from basics to advanced concepts including goroutines, channels, and building microservices.", "category": "Programming", "tags": ["go", "golang", "concurrency", "microservices"], "difficulty": "intermediate", "duration_hours": 28, "modules": ["Go Basics", "Structs & Interfaces", "Goroutines", "Channels", "Web Servers", "Testing"], "resources": [{"type": "video", "title": "Go Tour"}, {"type": "exercise", "title": "Exercism Go Track"}]},
    
    # Data Science (6)
    {"title": "Introduction to Data Science", "description": "Fundamentals of data science including statistics, data wrangling, and exploratory data analysis.", "category": "Data Science", "tags": ["data-science", "statistics", "pandas", "beginner"], "difficulty": "beginner", "duration_hours": 22, "modules": ["What is Data Science", "Statistics Basics", "Pandas Fundamentals", "Data Cleaning", "EDA Techniques", "Visualization Basics"], "resources": [{"type": "video", "title": "Data Science Intro"}, {"type": "dataset", "title": "Kaggle Starter Datasets"}]},
    {"title": "Machine Learning with Scikit-Learn", "description": "Hands-on machine learning course covering supervised and unsupervised learning algorithms.", "category": "Data Science", "tags": ["machine-learning", "scikit-learn", "python", "ml"], "difficulty": "intermediate", "duration_hours": 35, "modules": ["ML Foundations", "Linear Models", "Decision Trees", "Ensemble Methods", "Clustering", "Model Evaluation"], "resources": [{"type": "video", "title": "ML Course by Andrew Ng"}, {"type": "notebook", "title": "Scikit-Learn Examples"}]},
    {"title": "Deep Learning Fundamentals", "description": "Neural networks, CNNs, RNNs, and modern deep learning architectures with PyTorch.", "category": "Data Science", "tags": ["deep-learning", "neural-networks", "pytorch", "advanced"], "difficulty": "advanced", "duration_hours": 45, "modules": ["Neural Network Basics", "CNNs", "RNNs & LSTMs", "Transformers", "GANs", "Transfer Learning"], "resources": [{"type": "video", "title": "Fast.ai Course"}, {"type": "paper", "title": "Attention Is All You Need"}]},
    {"title": "Data Visualization Mastery", "description": "Create compelling data visualizations using Matplotlib, Seaborn, and Plotly.", "category": "Data Science", "tags": ["visualization", "matplotlib", "seaborn", "plotly"], "difficulty": "beginner", "duration_hours": 18, "modules": ["Matplotlib Basics", "Seaborn Statistical Plots", "Interactive Plotly Charts", "Dashboard Design", "Storytelling with Data", "Best Practices"], "resources": [{"type": "video", "title": "Data Viz Masterclass"}, {"type": "gallery", "title": "D3 Gallery Examples"}]},
    {"title": "Natural Language Processing", "description": "Text processing, sentiment analysis, named entity recognition, and language models.", "category": "Data Science", "tags": ["nlp", "text-mining", "transformers", "python"], "difficulty": "advanced", "duration_hours": 38, "modules": ["Text Preprocessing", "Bag of Words & TF-IDF", "Word Embeddings", "Sequence Models", "Transformers & BERT", "Text Generation"], "resources": [{"type": "video", "title": "NLP with Python"}, {"type": "notebook", "title": "HuggingFace Tutorials"}]},
    {"title": "Big Data with PySpark", "description": "Process large-scale datasets using Apache Spark and PySpark for data engineering.", "category": "Data Science", "tags": ["big-data", "spark", "pyspark", "data-engineering"], "difficulty": "advanced", "duration_hours": 32, "modules": ["Spark Architecture", "RDDs", "DataFrames", "Spark SQL", "Spark ML", "Streaming"], "resources": [{"type": "video", "title": "PySpark Tutorial"}, {"type": "exercise", "title": "Databricks Notebooks"}]},
    
    # Mathematics (6)
    {"title": "Linear Algebra for ML", "description": "Essential linear algebra concepts needed for machine learning and data science.", "category": "Mathematics", "tags": ["linear-algebra", "math", "ml-foundations", "matrices"], "difficulty": "intermediate", "duration_hours": 20, "modules": ["Vectors & Matrices", "Matrix Operations", "Eigenvalues", "SVD", "PCA Foundations", "Applications in ML"], "resources": [{"type": "video", "title": "3Blue1Brown Linear Algebra"}, {"type": "exercise", "title": "MIT OCW Problem Sets"}]},
    {"title": "Calculus Essentials", "description": "Differential and integral calculus with applications in optimization and machine learning.", "category": "Mathematics", "tags": ["calculus", "math", "optimization", "derivatives"], "difficulty": "intermediate", "duration_hours": 24, "modules": ["Limits & Continuity", "Derivatives", "Integrals", "Multivariable Calculus", "Gradient Descent", "Optimization"], "resources": [{"type": "video", "title": "Essence of Calculus"}, {"type": "textbook", "title": "Calculus by Stewart"}]},
    {"title": "Probability & Statistics", "description": "Comprehensive probability theory and statistical methods for data analysis.", "category": "Mathematics", "tags": ["probability", "statistics", "math", "hypothesis-testing"], "difficulty": "beginner", "duration_hours": 26, "modules": ["Probability Basics", "Distributions", "Hypothesis Testing", "Regression", "Bayesian Statistics", "A/B Testing"], "resources": [{"type": "video", "title": "Statistics 101"}, {"type": "exercise", "title": "Statistical Problem Sets"}]},
    {"title": "Discrete Mathematics", "description": "Logic, set theory, graph theory, and combinatorics for computer science.", "category": "Mathematics", "tags": ["discrete-math", "logic", "graph-theory", "combinatorics"], "difficulty": "beginner", "duration_hours": 22, "modules": ["Logic & Proofs", "Set Theory", "Relations & Functions", "Graph Theory", "Combinatorics", "Number Theory"], "resources": [{"type": "video", "title": "Discrete Math Course"}, {"type": "textbook", "title": "Rosen Discrete Math"}]},
    {"title": "Optimization Theory", "description": "Mathematical optimization techniques including convex optimization and gradient methods.", "category": "Mathematics", "tags": ["optimization", "convex", "gradient", "advanced-math"], "difficulty": "advanced", "duration_hours": 30, "modules": ["Convex Sets & Functions", "Linear Programming", "Gradient Methods", "Constrained Optimization", "Stochastic Optimization", "Applications"], "resources": [{"type": "video", "title": "Convex Optimization by Boyd"}, {"type": "paper", "title": "Optimization Methods Overview"}]},
    {"title": "Information Theory", "description": "Entropy, mutual information, coding theory, and applications in machine learning.", "category": "Mathematics", "tags": ["information-theory", "entropy", "coding", "advanced-math"], "difficulty": "advanced", "duration_hours": 20, "modules": ["Entropy", "Mutual Information", "Channel Capacity", "Source Coding", "KL Divergence", "Applications in ML"], "resources": [{"type": "video", "title": "Information Theory Lectures"}, {"type": "textbook", "title": "Elements of Information Theory"}]},
    
    # Design (6)
    {"title": "UI/UX Design Fundamentals", "description": "Core principles of user interface and user experience design.", "category": "Design", "tags": ["ui", "ux", "design", "beginner"], "difficulty": "beginner", "duration_hours": 18, "modules": ["Design Thinking", "User Research", "Wireframing", "Prototyping", "Usability Testing", "Design Systems"], "resources": [{"type": "video", "title": "Google UX Course"}, {"type": "tool", "title": "Figma Tutorial"}]},
    {"title": "Responsive Web Design", "description": "Build responsive, mobile-first websites using modern CSS techniques.", "category": "Design", "tags": ["responsive", "css", "mobile-first", "web"], "difficulty": "beginner", "duration_hours": 15, "modules": ["CSS Grid", "Flexbox", "Media Queries", "Mobile-First Strategy", "CSS Animations", "Performance"], "resources": [{"type": "video", "title": "CSS Grid & Flexbox"}, {"type": "exercise", "title": "Frontend Mentor Challenges"}]},
    {"title": "Design Systems & Component Libraries", "description": "Build scalable design systems and reusable component libraries.", "category": "Design", "tags": ["design-systems", "components", "scalable", "intermediate"], "difficulty": "intermediate", "duration_hours": 22, "modules": ["Atomic Design", "Token Systems", "Component APIs", "Documentation", "Versioning", "Accessibility"], "resources": [{"type": "video", "title": "Design Systems Course"}, {"type": "example", "title": "Material Design Docs"}]},
    {"title": "Motion Design for Web", "description": "Create engaging animations and micro-interactions for web interfaces.", "category": "Design", "tags": ["animation", "motion", "micro-interactions", "css"], "difficulty": "intermediate", "duration_hours": 16, "modules": ["Animation Principles", "CSS Transitions", "Keyframe Animations", "JS Animation Libraries", "SVG Animation", "Performance"], "resources": [{"type": "video", "title": "Web Animation Workshop"}, {"type": "codepen", "title": "Animation Examples"}]},
    {"title": "Figma Advanced Techniques", "description": "Master advanced Figma features including auto-layout, variants, and plugins.", "category": "Design", "tags": ["figma", "prototyping", "design-tool", "advanced"], "difficulty": "advanced", "duration_hours": 20, "modules": ["Auto Layout", "Variants & Properties", "Interactive Components", "Plugins Development", "Design Tokens", "Handoff"], "resources": [{"type": "video", "title": "Figma Mastery"}, {"type": "plugin", "title": "Must-Have Figma Plugins"}]},
    {"title": "Accessibility in Design", "description": "Design inclusive, accessible interfaces that work for everyone.", "category": "Design", "tags": ["accessibility", "a11y", "inclusive", "wcag"], "difficulty": "intermediate", "duration_hours": 14, "modules": ["WCAG Guidelines", "Color Contrast", "Screen Readers", "Keyboard Navigation", "ARIA Attributes", "Testing Tools"], "resources": [{"type": "video", "title": "A11y Fundamentals"}, {"type": "checklist", "title": "WCAG 2.1 Checklist"}]},
    
    # Business (6)
    {"title": "Product Management Essentials", "description": "Learn to manage products from ideation to launch with agile methodologies.", "category": "Business", "tags": ["product-management", "agile", "strategy", "beginner"], "difficulty": "beginner", "duration_hours": 20, "modules": ["Product Thinking", "Market Research", "Roadmapping", "Agile & Scrum", "Metrics & KPIs", "Launch Strategy"], "resources": [{"type": "video", "title": "PM Crash Course"}, {"type": "template", "title": "Product Roadmap Template"}]},
    {"title": "Digital Marketing Analytics", "description": "Analyze digital marketing campaigns using data-driven approaches.", "category": "Business", "tags": ["marketing", "analytics", "digital", "data-driven"], "difficulty": "beginner", "duration_hours": 16, "modules": ["Marketing Fundamentals", "Google Analytics", "SEO Basics", "Social Media Metrics", "A/B Testing", "ROI Analysis"], "resources": [{"type": "video", "title": "Digital Marketing Course"}, {"type": "tool", "title": "Google Analytics Guide"}]},
    {"title": "Business Intelligence with SQL", "description": "Extract business insights from data using SQL queries and BI tools.", "category": "Business", "tags": ["sql", "bi", "reporting", "data-analysis"], "difficulty": "intermediate", "duration_hours": 24, "modules": ["SQL Fundamentals", "Advanced Queries", "Window Functions", "Data Modeling", "BI Dashboards", "Automated Reports"], "resources": [{"type": "video", "title": "SQL for Analytics"}, {"type": "exercise", "title": "SQL Practice Problems"}]},
    {"title": "Entrepreneurship & Startups", "description": "Build and scale a startup from idea to product-market fit.", "category": "Business", "tags": ["startup", "entrepreneurship", "business-model", "mvp"], "difficulty": "beginner", "duration_hours": 18, "modules": ["Idea Validation", "Business Model Canvas", "MVP Development", "Funding & Pitch", "Growth Strategies", "Legal Basics"], "resources": [{"type": "video", "title": "Startup School"}, {"type": "template", "title": "Business Model Canvas"}]},
    {"title": "Data-Driven Decision Making", "description": "Use data analytics to make better business decisions and strategies.", "category": "Business", "tags": ["decision-making", "analytics", "strategy", "data"], "difficulty": "intermediate", "duration_hours": 20, "modules": ["Data Literacy", "Statistical Thinking", "Dashboard Design", "Predictive Analytics", "Decision Frameworks", "Case Studies"], "resources": [{"type": "video", "title": "Data-Driven Leadership"}, {"type": "case-study", "title": "Harvard Business Cases"}]},
    {"title": "Project Management Professional", "description": "Comprehensive project management covering waterfall, agile, and hybrid approaches.", "category": "Business", "tags": ["project-management", "pmp", "agile", "leadership"], "difficulty": "intermediate", "duration_hours": 35, "modules": ["PM Frameworks", "Scope & Planning", "Risk Management", "Stakeholder Management", "Agile Methodologies", "PMP Prep"], "resources": [{"type": "video", "title": "PMP Prep Course"}, {"type": "guide", "title": "PMBOK Guide Summary"}]},
]


# ─────────────────────────────────────────────
# SAMPLE USERS
# ─────────────────────────────────────────────
def _hash_password(password):
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


USERS = [
    {"name": "Alice Chen", "email": "alice@example.com", "password": "password123", "skills": ["python", "statistics"], "interests": ["machine-learning", "data-science"], "learning_goals": ["Become a data scientist", "Master deep learning"], "skill_level": "intermediate"},
    {"name": "Bob Kumar", "email": "bob@example.com", "password": "password123", "skills": ["javascript", "html", "css"], "interests": ["web-dev", "ui-design"], "learning_goals": ["Become a full-stack developer"], "skill_level": "beginner"},
    {"name": "Carol Smith", "email": "carol@example.com", "password": "password123", "skills": ["python", "sql", "math"], "interests": ["data-science", "business-intelligence"], "learning_goals": ["Transition to data engineering", "Learn big data tools"], "skill_level": "advanced"},
    {"name": "David Park", "email": "david@example.com", "password": "password123", "skills": ["design", "figma"], "interests": ["ui-design", "motion-design", "accessibility"], "learning_goals": ["Build a design portfolio", "Learn design systems"], "skill_level": "intermediate"},
    {"name": "Eva Martinez", "email": "eva@example.com", "password": "password123", "skills": ["marketing", "analytics"], "interests": ["digital-marketing", "product-management", "data-analysis"], "learning_goals": ["Become a product manager", "Learn SQL for analytics"], "skill_level": "beginner"},
]


def seed_database():
    """
    Seeds the database with sample data.
    Drops existing data and inserts fresh samples.
    """
    client, db = get_seed_db()
    
    print("🗑️  Clearing existing data...")
    db.users.drop()
    db.courses.drop()
    db.user_activity.drop()
    db.recommendations.drop()
    db.feedback.drop()
    
    # ── Insert Courses ──
    print("📚 Inserting 30 sample courses...")
    course_result = db.courses.insert_many(COURSES)
    course_ids = course_result.inserted_ids
    print(f"   ✅ Inserted {len(course_ids)} courses")
    
    # ── Insert Users ──
    print("👤 Inserting 5 sample users...")
    user_docs = []
    for u in USERS:
        user_docs.append({
            "name": u["name"],
            "email": u["email"],
            "password_hash": _hash_password(u["password"]),
            "skills": u["skills"],
            "interests": u["interests"],
            "learning_goals": u["learning_goals"],
            "skill_level": u["skill_level"],
            "created_at": datetime.utcnow()
        })
    user_result = db.users.insert_many(user_docs)
    user_ids = user_result.inserted_ids
    print(f"   ✅ Inserted {len(user_ids)} users")
    
    # ── Generate Activity Data ──
    print("📊 Generating user activity data...")
    activities = []
    now = datetime.utcnow()
    
    # Map users to likely course interests by index
    user_course_preferences = {
        0: list(range(0, 12)),   # Alice: Programming + Data Science
        1: list(range(0, 6)) + list(range(18, 24)),  # Bob: Programming + Design
        2: list(range(6, 18)),   # Carol: Data Science + Math
        3: list(range(18, 24)),  # David: Design
        4: list(range(24, 30)),  # Eva: Business
    }
    
    for user_idx, user_id in enumerate(user_ids):
        preferred_courses = user_course_preferences[user_idx]
        # Each user interacts with 5-8 courses
        num_interactions = random.randint(5, 8)
        selected_courses = random.sample(preferred_courses, min(num_interactions, len(preferred_courses)))
        
        for course_idx in selected_courses:
            course_id = course_ids[course_idx]
            # Generate 1-3 activities per course
            for _ in range(random.randint(1, 3)):
                action = random.choice(["view", "view", "quiz", "complete"])
                activity = {
                    "user_id": user_id,
                    "course_id": course_id,
                    "action": action,
                    "time_spent_minutes": random.randint(5, 120),
                    "quiz_score": random.randint(40, 100) if action == "quiz" else None,
                    "timestamp": now - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))
                }
                activities.append(activity)
    
    db.user_activity.insert_many(activities)
    print(f"   ✅ Generated {len(activities)} activity records")
    
    # ── Generate Feedback Data ──
    print("💬 Generating feedback data...")
    feedbacks = []
    for user_idx, user_id in enumerate(user_ids):
        preferred_courses = user_course_preferences[user_idx]
        # Each user gives feedback on 2-4 courses
        feedback_courses = random.sample(preferred_courses, min(3, len(preferred_courses)))
        for course_idx in feedback_courses:
            feedbacks.append({
                "user_id": user_id,
                "course_id": course_ids[course_idx],
                "rating": random.randint(3, 5),
                "liked": random.choice([True, True, False]),
                "comment": random.choice([
                    "Great course, very helpful!",
                    "Good content but could be more detailed.",
                    "Excellent for beginners.",
                    "Challenging but rewarding.",
                    "Well-structured curriculum.",
                    ""
                ]),
                "timestamp": now - timedelta(days=random.randint(0, 20))
            })
    
    db.feedback.insert_many(feedbacks)
    print(f"   ✅ Generated {len(feedbacks)} feedback records")
    
    # ── Create indexes ──
    print("🔧 Creating indexes...")
    db.users.create_index("email", unique=True)
    db.user_activity.create_index([("user_id", 1), ("timestamp", -1)])
    db.recommendations.create_index([("user_id", 1), ("generated_at", -1)])
    db.feedback.create_index([("user_id", 1), ("course_id", 1)])
    
    print("\n🎉 Database seeded successfully!")
    print(f"   📚 {len(course_ids)} courses")
    print(f"   👤 {len(user_ids)} users")
    print(f"   📊 {len(activities)} activities")
    print(f"   💬 {len(feedbacks)} feedbacks")
    print(f"\n   Login with: alice@example.com / password123")
    
    client.close()


if __name__ == "__main__":
    seed_database()
