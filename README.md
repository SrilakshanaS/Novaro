# 🧠 AI Smart Study

An intelligent, personalized learning platform that uses **machine learning** to analyze student behavior and deliver adaptive course recommendations, learning paths, and study resources.

## ✨ Features

- **🎯 ML-Powered Recommendations** — Hybrid content-based + collaborative filtering using scikit-learn
- **🗺️ Personalized Learning Paths** — Ordered course sequences optimized for your goals
- **📊 Progress Analytics** — Real-time charts showing quiz trends, skill radar, time per category
- **💡 Adaptive AI** — Recommendations improve after each interaction, quiz, and feedback
- **🔐 JWT Authentication** — Secure registration and login
- **📱 Responsive Design** — Modern dark theme with glassmorphism, works on all devices

## 🏗️ Architecture

```
ai_smart_study/
├── backend/                    # Flask REST API
│   ├── app.py                 # App factory & entry point
│   ├── config.py              # Configuration
│   ├── requirements.txt       # Python dependencies
│   ├── database/              # MongoDB connection & seeder
│   ├── models/                # Data model helpers
│   ├── routes/                # API route blueprints
│   └── services/              # Business logic layer
├── models/                    # ML Recommendation Engine
│   ├── recommendation_engine.py  # Hybrid recommender
│   ├── content_based.py       # TF-IDF cosine similarity
│   ├── collaborative.py      # SVD + KNN collaborative filtering
│   └── feature_engineering.py # Feature extraction & preprocessing
├── frontend/                  # HTML/CSS/JS dashboard
│   ├── index.html            # Login/register page
│   ├── dashboard.html        # Main dashboard
│   ├── css/style.css         # Design system
│   └── js/                   # Modular JavaScript
└── README.md
```

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask, Flask-JWT-Extended |
| ML Engine | Scikit-learn, Pandas, NumPy |
| Database | MongoDB (PyMongo) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Charts | Chart.js |
| Auth | JWT (JSON Web Tokens) |

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+**
- **MongoDB** running locally on `localhost:27017`
- **pip** (Python package manager)

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Seed the Database

```bash
python -m backend.database.seed_data
```

This creates:
- 📚 30 sample courses across 5 categories
- 👤 5 sample users with activity history
- 📊 Activity and feedback data for testing

### 3. Start the Server

```bash
python -m backend.app
```

Visit **http://localhost:5000** in your browser.

### 4. Login

Use any sample account:
- **Email:** `alice@example.com` / **Password:** `password123`
- **Email:** `bob@example.com` / **Password:** `password123`

Or register a new account!

## 📡 API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/register` | ❌ | Create new user |
| POST | `/api/login` | ❌ | Authenticate & get JWT |
| GET | `/api/get-recommendations` | ✅ | Get ML-powered recommendations |
| POST | `/api/update-progress` | ✅ | Log activity (view/quiz/complete) |
| POST | `/api/submit-feedback` | ✅ | Rate a course (1-5 stars) |
| GET | `/api/profile` | ✅ | Get user profile + stats |
| PUT | `/api/profile` | ✅ | Update profile |
| GET | `/api/courses` | ✅ | List all courses |
| GET | `/api/analytics` | ✅ | Get chart data |
| GET | `/api/health` | ❌ | Health check |

## 🤖 ML Recommendation Engine

### Hybrid Approach

1. **Content-Based Filtering**
   - TF-IDF vectorization of course descriptions, tags, and user interests
   - Cosine similarity matching
   - Difficulty level matching (growth-oriented)
   - Weak area boosting (prioritizes low-score categories)

2. **Collaborative Filtering**
   - User-item interaction matrix from activities + ratings
   - TruncatedSVD for matrix factorization
   - KNN to find similar learners
   - Weighted aggregation from similar users

3. **Adaptive Weighting**
   - Cold start (< 5 interactions): 85% content-based, 15% collaborative
   - Established user: 60% content-based, 40% collaborative

### Personalization Features

- **Confidence Scoring** — Each recommendation includes a 0-1 confidence value
- **Weak Area Detection** — Boosts categories with below-average quiz scores
- **Feedback Loop** — Likes/dislikes and star ratings refine future suggestions
- **Learning Path Generation** — Orders courses by difficulty progression

## 📸 Dashboard Sections

1. **Overview** — Stats cards, quiz trend chart, time-per-category chart, recent activity
2. **Recommendations** — ML-generated course cards with confidence badges and feedback buttons
3. **Learning Path** — Interactive horizontal timeline showing suggested course order
4. **Analytics** — Skill radar, weekly activity, category progress bars
5. **Profile** — User info, skills, interests, learning goals
6. **Course Catalog** — Browse all 30 courses

## 📝 License

MIT
