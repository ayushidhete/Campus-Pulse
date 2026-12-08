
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
        "connectivity", "router"
    ],

    "C02": [
        "hostel room", "room allocation", "warden",
        "hostel rules", "hostel facility"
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


def classify_complaint(title, description, location):
    """
    Classify a complaint using its title, description and location.

    Returns:
        category: Complaint category name
        department: Recommended department
        confidence: Rule-based confidence indicator
    """

    # Validate input
    if not all(
        isinstance(value, str) and value.strip()
        for value in [title, description, location]
    ):
        return {
            "category": CATEGORIES["C10"]["name"],
            "department": DEPARTMENTS["D10"],
            "confidence": 0.0
        }

    # Combine title and description for classification.
    # Location is kept separate because it describes
    # where the complaint occurred, not its category.

    complaint_text = f"{title} {description}".lower().strip()

    scores = {}

    # Count matching keywords for each category
    for category_id, keywords in CATEGORY_KEYWORDS.items():

        score = sum(
            1 for keyword in keywords
            if keyword in complaint_text
        )

        scores[category_id] = score

    # Find the highest matching score
    max_score = max(scores.values())

    # No matching keywords: send for manual review
    if max_score == 0:
        return {
            "category": CATEGORIES["C10"]["name"],
            "department": DEPARTMENTS["D10"],
            "confidence": 0.0
        }

    # Check whether multiple categories have the same score
    matching_categories = [
        category_id
        for category_id, score in scores.items()
        if score == max_score
    ]

    # Ambiguous classification: send for manual review
    if len(matching_categories) > 1:
        return {
            "category": CATEGORIES["C10"]["name"],
            "department": DEPARTMENTS["D10"],
            "confidence": 0.0
        }

    # Select the final category
    best_category = matching_categories[0]

    # Find the recommended department
    department_id = CATEGORY_TO_DEPARTMENT[best_category]

    # Rule-based confidence indicator (not a model probability)
    confidence = min(0.95, 0.60 + (0.10 * (max_score - 1)))

    return {
        "category": CATEGORIES[best_category]["name"],
        "department": DEPARTMENTS[department_id],
        "confidence": round(confidence, 2)
    }
