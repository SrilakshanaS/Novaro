"""
Course model helpers.
Serialization and utility functions for course documents.
"""


def serialize_course(course_doc):
    """
    Convert MongoDB course document to JSON-serializable dict.
    """
    if not course_doc:
        return None
    return {
        "id": str(course_doc["_id"]),
        "title": course_doc.get("title", ""),
        "description": course_doc.get("description", ""),
        "category": course_doc.get("category", ""),
        "tags": course_doc.get("tags", []),
        "difficulty": course_doc.get("difficulty", "beginner"),
        "duration_hours": course_doc.get("duration_hours", 0),
        "modules": course_doc.get("modules", []),
        "resources": course_doc.get("resources", [])
    }


def serialize_courses(course_docs):
    """Serialize a list of course documents."""
    return [serialize_course(c) for c in course_docs if c]
