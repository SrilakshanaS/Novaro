"""
Assessment Routes.
Handles onboarding assessment: psychological well-being questionnaire
and user-selected subject-level tests.
"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId
from backend.database.db import get_db

assessment_bp = Blueprint("assessment", __name__)


# ═══════════════════════════════════════════════════════
#  QUESTION BANKS
# ═══════════════════════════════════════════════════════

# Psychological well-being questions (PHQ-A / SDQ inspired)
# Scoring: Never=0, Sometimes=1, Often=2
# Positive questions are reverse-scored (Often=0, Sometimes=1, Never=2)
PSYCHOLOGICAL_QUESTIONS = [
    {
        "id": "psy_1",
        "text": "I feel happy and cheerful most of the time",
        "category": "emotional",
        "positive": True,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_2",
        "text": "I worry a lot about things",
        "category": "anxiety",
        "positive": False,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_3",
        "text": "I find it hard to concentrate on my studies",
        "category": "focus",
        "positive": False,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_4",
        "text": "I feel lonely even when others are around",
        "category": "social",
        "positive": False,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_5",
        "text": "I often feel tired or low on energy",
        "category": "energy",
        "positive": False,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_6",
        "text": "I get easily upset or frustrated",
        "category": "emotional_regulation",
        "positive": False,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_7",
        "text": "I feel confident about my ability to learn new things",
        "category": "self_efficacy",
        "positive": True,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_8",
        "text": "I have trouble sleeping at night",
        "category": "sleep",
        "positive": False,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_9",
        "text": "I enjoy spending time with friends and family",
        "category": "social_connection",
        "positive": True,
        "options": ["Never", "Sometimes", "Often"]
    },
    {
        "id": "psy_10",
        "text": "I feel motivated to try new things and learn",
        "category": "motivation",
        "positive": True,
        "options": ["Never", "Sometimes", "Often"]
    }
]

# Subject test question banks (5 questions each, 4 options, middle-school level)
SUBJECT_QUESTIONS = {
    "mathematics": {
        "name": "Mathematics",
        "icon": "🧮",
        "questions": [
            {
                "id": "math_1",
                "text": "What is the value of 15% of 200?",
                "options": ["20", "25", "30", "35"],
                "correct": 2
            },
            {
                "id": "math_2",
                "text": "If x + 7 = 15, what is the value of x?",
                "options": ["6", "7", "8", "9"],
                "correct": 2
            },
            {
                "id": "math_3",
                "text": "What is the area of a triangle with base 10 cm and height 6 cm?",
                "options": ["60 cm²", "30 cm²", "16 cm²", "20 cm²"],
                "correct": 1
            },
            {
                "id": "math_4",
                "text": "What is the next number in the sequence: 2, 6, 18, 54, ...?",
                "options": ["108", "162", "72", "216"],
                "correct": 1
            },
            {
                "id": "math_5",
                "text": "Simplify: 3(2x + 4) − 2x",
                "options": ["4x + 12", "4x + 4", "8x + 12", "6x + 12"],
                "correct": 0
            }
        ]
    },
    "logical_reasoning": {
        "name": "Logical Reasoning",
        "icon": "🧩",
        "questions": [
            {
                "id": "logic_1",
                "text": "If all Bloops are Razzies and all Razzies are Lazzies, then all Bloops are definitely:",
                "options": ["Razzies only", "Lazzies", "Neither", "Cannot determine"],
                "correct": 1
            },
            {
                "id": "logic_2",
                "text": "Which number completes the pattern? 3, 5, 9, 15, 23, ___",
                "options": ["29", "31", "33", "35"],
                "correct": 2
            },
            {
                "id": "logic_3",
                "text": "If APPLE is coded as 50 (A=1, P=16, P=16, L=12, E=5), what is the code for CAT?",
                "options": ["24", "27", "22", "26"],
                "correct": 0
            },
            {
                "id": "logic_4",
                "text": "A clock shows 3:15. What is the angle between the hour and minute hands?",
                "options": ["0°", "7.5°", "15°", "22.5°"],
                "correct": 1
            },
            {
                "id": "logic_5",
                "text": "If you rearrange the letters 'CIFAIPC', you get the name of a(n):",
                "options": ["City", "Animal", "Ocean", "Country"],
                "correct": 2
            }
        ]
    },
    "english": {
        "name": "English Language",
        "icon": "📖",
        "questions": [
            {
                "id": "eng_1",
                "text": "Choose the correct word: 'She has been working here ____ 2019.'",
                "options": ["from", "since", "for", "until"],
                "correct": 1
            },
            {
                "id": "eng_2",
                "text": "What is the synonym of 'diligent'?",
                "options": ["Lazy", "Hardworking", "Careless", "Slow"],
                "correct": 1
            },
            {
                "id": "eng_3",
                "text": "Identify the type of sentence: 'What a beautiful day it is!'",
                "options": ["Interrogative", "Declarative", "Exclamatory", "Imperative"],
                "correct": 2
            },
            {
                "id": "eng_4",
                "text": "Which word is spelled correctly?",
                "options": ["Accomodate", "Accommodate", "Acommodate", "Acomodate"],
                "correct": 1
            },
            {
                "id": "eng_5",
                "text": "'The cake was eaten by the children.' This sentence is in which voice?",
                "options": ["Active voice", "Passive voice", "Imperative voice", "Direct voice"],
                "correct": 1
            }
        ]
    },
    "science": {
        "name": "Science",
        "icon": "🔬",
        "questions": [
            {
                "id": "sci_1",
                "text": "What is the chemical symbol for water?",
                "options": ["HO", "H₂O", "OH₂", "H₃O"],
                "correct": 1
            },
            {
                "id": "sci_2",
                "text": "Which planet is known as the Red Planet?",
                "options": ["Jupiter", "Venus", "Mars", "Saturn"],
                "correct": 2
            },
            {
                "id": "sci_3",
                "text": "What is the powerhouse of the cell?",
                "options": ["Nucleus", "Ribosome", "Mitochondria", "Chloroplast"],
                "correct": 2
            },
            {
                "id": "sci_4",
                "text": "What type of energy does a moving car have?",
                "options": ["Potential energy", "Kinetic energy", "Chemical energy", "Thermal energy"],
                "correct": 1
            },
            {
                "id": "sci_5",
                "text": "Which gas do plants absorb from the atmosphere during photosynthesis?",
                "options": ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"],
                "correct": 2
            }
        ]
    },
    "general_knowledge": {
        "name": "General Knowledge",
        "icon": "🌍",
        "questions": [
            {
                "id": "gk_1",
                "text": "Which is the largest ocean in the world?",
                "options": ["Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean"],
                "correct": 3
            },
            {
                "id": "gk_2",
                "text": "Who painted the Mona Lisa?",
                "options": ["Vincent van Gogh", "Pablo Picasso", "Leonardo da Vinci", "Michelangelo"],
                "correct": 2
            },
            {
                "id": "gk_3",
                "text": "What is the capital of Japan?",
                "options": ["Beijing", "Seoul", "Tokyo", "Bangkok"],
                "correct": 2
            },
            {
                "id": "gk_4",
                "text": "Which instrument is used to measure temperature?",
                "options": ["Barometer", "Thermometer", "Speedometer", "Altimeter"],
                "correct": 1
            },
            {
                "id": "gk_5",
                "text": "How many continents are there on Earth?",
                "options": ["5", "6", "7", "8"],
                "correct": 2
            }
        ]
    }
}

# Available subjects for selection
AVAILABLE_SUBJECTS = [
    {"id": "mathematics", "name": "Mathematics", "icon": "🧮", "description": "Arithmetic, algebra & geometry"},
    {"id": "logical_reasoning", "name": "Logical Reasoning", "icon": "🧩", "description": "Patterns, sequences & puzzles"},
    {"id": "english", "name": "English Language", "icon": "📖", "description": "Vocabulary, grammar & comprehension"},
    {"id": "science", "name": "Science", "icon": "🔬", "description": "Physics, chemistry & biology"},
    {"id": "general_knowledge", "name": "General Knowledge", "icon": "🌍", "description": "Geography, history & current affairs"},
]


# ═══════════════════════════════════════════════════════
#  SCORING HELPERS
# ═══════════════════════════════════════════════════════

def score_psychological(responses):
    """
    Score the psychological well-being questionnaire.
    
    Args:
        responses: list of {question_id, answer_index} dicts
    
    Returns:
        dict with total_score, max_score, risk_level, category_scores
    """
    question_map = {q["id"]: q for q in PSYCHOLOGICAL_QUESTIONS}
    total = 0
    category_scores = {}
    
    for resp in responses:
        q = question_map.get(resp.get("question_id"))
        if not q:
            continue
        
        answer_idx = resp.get("answer_index", 0)
        
        # For positive questions: Often=0, Sometimes=1, Never=2
        # For negative questions: Never=0, Sometimes=1, Often=2
        if q["positive"]:
            score = 2 - answer_idx  # Reverse: Often(2)→0, Sometimes(1)→1, Never(0)→2
        else:
            score = answer_idx  # Direct: Never(0)→0, Sometimes(1)→1, Often(2)→2
        
        total += score
        category_scores[q["category"]] = score
    
    # Risk levels: 0-6 healthy, 7-13 needs_attention, 14-20 at_risk
    if total <= 6:
        risk_level = "healthy"
    elif total <= 13:
        risk_level = "needs_attention"
    else:
        risk_level = "at_risk"
    
    return {
        "total_score": total,
        "max_score": 20,
        "risk_level": risk_level,
        "category_scores": category_scores
    }


def score_subject_test(subject_id, responses):
    """
    Score a subject test.
    
    Args:
        subject_id: key from SUBJECT_QUESTIONS
        responses: list of {question_id, answer_index} dicts
    
    Returns:
        dict with correct_count, total, level
    """
    subject = SUBJECT_QUESTIONS.get(subject_id)
    if not subject:
        return None
    
    question_map = {q["id"]: q for q in subject["questions"]}
    correct = 0
    
    for resp in responses:
        q = question_map.get(resp.get("question_id"))
        if not q:
            continue
        if resp.get("answer_index") == q["correct"]:
            correct += 1
    
    # Skill levels: 0-1 weak, 2-3 average, 4-5 strong
    if correct <= 1:
        level = "weak"
    elif correct <= 3:
        level = "average"
    else:
        level = "strong"
    
    return {
        "correct_count": correct,
        "total": len(subject["questions"]),
        "level": level,
        "subject_name": subject["name"]
    }


# ═══════════════════════════════════════════════════════
#  ROUTES
# ═══════════════════════════════════════════════════════

@assessment_bp.route("/api/assessment/questions", methods=["GET"])
@jwt_required()
def get_questions():
    """
    Return all question banks for the onboarding assessment.
    Does NOT include correct answers for subject tests.
    
    Returns:
        200: {
            psychological_questions: [...],
            available_subjects: [...],
            subject_questions: {subject_id: {name, icon, questions: [...]}}
        }
    """
    # Strip correct answers from subject questions before sending
    safe_subjects = {}
    for subj_id, subj_data in SUBJECT_QUESTIONS.items():
        safe_questions = []
        for q in subj_data["questions"]:
            safe_questions.append({
                "id": q["id"],
                "text": q["text"],
                "options": q["options"]
            })
        safe_subjects[subj_id] = {
            "name": subj_data["name"],
            "icon": subj_data["icon"],
            "questions": safe_questions
        }
    
    return jsonify({
        "psychological_questions": PSYCHOLOGICAL_QUESTIONS,
        "available_subjects": AVAILABLE_SUBJECTS,
        "subject_questions": safe_subjects
    }), 200


@assessment_bp.route("/api/assessment", methods=["POST"])
@jwt_required()
def submit_assessment():
    """
    Submit onboarding assessment results.
    
    Request Body:
        {
            "psychological_responses": [{"question_id": "psy_1", "answer_index": 2}, ...],
            "selected_subjects": ["mathematics", "science"],
            "subject_responses": {
                "mathematics": [{"question_id": "math_1", "answer_index": 1}, ...],
                "science": [{"question_id": "sci_1", "answer_index": 2}, ...]
            }
        }
    
    Returns:
        200: { results: { psychological: {...}, subjects: [...] } }
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        psych_responses = data.get("psychological_responses", [])
        selected_subjects = data.get("selected_subjects", [])
        subject_responses = data.get("subject_responses", {})
        
        # Validate
        if len(psych_responses) < 10:
            return jsonify({"error": "Please answer all psychological questions"}), 400
        
        if len(selected_subjects) < 2:
            return jsonify({"error": "Please select at least 2 subjects"}), 400
        
        # Score psychological assessment
        psych_result = score_psychological(psych_responses)
        
        # Score subject tests
        subject_results = []
        for subj_id in selected_subjects:
            subj_resp = subject_responses.get(subj_id, [])
            result = score_subject_test(subj_id, subj_resp)
            if result:
                result["subject_id"] = subj_id
                subject_results.append(result)
        
        # Build assessment document
        now = datetime.utcnow()
        assessment_doc = {
            "psychological_assessment": {
                "score": psych_result["total_score"],
                "max_score": psych_result["max_score"],
                "risk_level": psych_result["risk_level"],
                "category_scores": psych_result["category_scores"],
                "responses": psych_responses,
                "completed_at": now
            },
            "subject_assessments": [
                {
                    "subject_id": r["subject_id"],
                    "subject_name": r["subject_name"],
                    "score": r["correct_count"],
                    "total": r["total"],
                    "level": r["level"],
                    "completed_at": now
                }
                for r in subject_results
            ],
            "onboarding_completed": True
        }
        
        # Update user in database
        db = get_db()
        db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": assessment_doc}
        )
        
        return jsonify({
            "message": "Assessment completed successfully",
            "results": {
                "psychological": {
                    "score": psych_result["total_score"],
                    "max_score": psych_result["max_score"],
                    "risk_level": psych_result["risk_level"],
                    "category_scores": psych_result["category_scores"]
                },
                "subjects": subject_results
            }
        }), 200
    
    except Exception as e:
        return jsonify({"error": f"Assessment submission failed: {str(e)}"}), 500
