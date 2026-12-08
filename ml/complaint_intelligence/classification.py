
# CampusPulse - Complaint Classification

from .complaint_categories import (
    CATEGORIES,
    DEPARTMENTS,
    CATEGORY_TO_DEPARTMENT
)


# Keywords associated with each complaint category

CATEGORY_KEYWORDS = {
    "C01": [
        "wifi", "wi-fi", "internet", "network",
        "connectivity", "router", "connection"
    ],

    "C02": [
        "hostel room", "room allocation", "warden",
        "hostel rules", "hostel facility", "hostel"
    ],

    "C03": [
        "projector", "desk", "bench", "classroom",
        "blackboard", "whiteboard", "classroom fan",
        "classroom ac"
    ],

    "C04": [
        "washroom", "toilet", "garbage", "cleanliness",
        "dirty", "dustbin", "cleaning", "sanitation"
    ],

    "C05": [
        "electricity", "power failure", "electric shock",
        "sparking", "switch", "light not working",
        "exposed wire"
    ],

    "C06": [
        "water leakage", "water supply", "no water",
        "drainage", "plumbing", "pipe leakage",
        "sewage", "water shortage"
    ],

    "C07": [
        "id card", "identity card", "transcript",
        "certificate", "documentation",
        "administrative", "admission"
    ],

    "C08": [
        "fee", "fees", "payment", "scholarship",
        "refund", "receipt", "tuition"
    ],

    "C09": [
        "security", "unauthorized access",
        "theft", "assault", "harassment",
        "unsafe", "intruder"
    ]
}


def classify_complaint(text, location=None):
    """
    Classify a complaint and recommend the responsible department.

    Returns category, department and confidence information.
    """

    if not isinstance(text, str) or not text.strip():
        return {
            "category_id": "C10",
            "category": CATEGORIES["C10"]["name"],
            "department_id": "D10",
            "department": DEPARTMENTS["D10"],
            "confidence": 0.0,
            "needs_review": True
        }

    complaint = text.lower().strip()

    scores = {}

    # Count matching keywords for every category
    for category_id, keywords in CATEGORY_KEYWORDS.items():

        score = sum(
            1 for keyword in keywords
            if keyword in complaint
        )

        scores[category_id] = score

    # Find category with the highest matching score
    best_category = max(scores, key=scores.get)

    # If no keyword matches, send for manual review
    if scores[best_category] == 0:
        best_category = "C10"

        return {
            "category_id": best_category,
            "category": CATEGORIES[best_category]["name"],
            "department_id": "D10",
            "department": DEPARTMENTS["D10"],
            "confidence": 0.0,
            "needs_review": True
        }

    # Identify ties between categories
    max_score = scores[best_category]

    tied_categories = [
        category_id
        for category_id, score in scores.items()
        if score == max_score
    ]

    # Ambiguous complaints require manual review
    if len(tied_categories) > 1:
        return {
            "category_id": "C10",
            "category": CATEGORIES["C10"]["name"],
            "department_id": "D10",
            "department": DEPARTMENTS["D10"],
            "confidence": 0.0,
            "needs_review": True
        }

    department_id = CATEGORY_TO_DEPARTMENT[best_category]

    return {
        "category_id": best_category,
        "category": CATEGORIES[best_category]["name"],
        "department_id": department_id,
        "department": DEPARTMENTS[department_id],
        "confidence": min(0.95, 0.5 + 0.1 * max_score),
        "needs_review": False
    }
