
# CampusPulse - ML-based Complaint Classification

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from .complaint_categories import (
    CATEGORIES,
    DEPARTMENTS,
    CATEGORY_TO_DEPARTMENT
)


MODEL_NAME = "all-MiniLM-L6-v2"

# Minimum similarity required to assign a category.
# This is an initial threshold and will be evaluated later.
CLASSIFICATION_THRESHOLD = 0.35

# Descriptions representing each complaint category
CATEGORY_DESCRIPTIONS = {
    "C01": (
        "Problems related to internet access, Wi-Fi connection, "
        "campus network, routers and connectivity."
    ),
    "C02": (
        "Problems related to hostel rooms, room allocation, "
        "wardens, hostel facilities and hostel administration."
    ),
    "C03": (
        "Problems related to classroom facilities, desks, benches, "
        "projectors, fans and classroom equipment."
    ),
    "C04": (
        "Problems related to dirty washrooms, garbage, sanitation, "
        "cleanliness and housekeeping."
    ),
    "C05": (
        "Problems related to electricity, power supply, "
        "electrical wiring, switches and lighting."
    ),
    "C06": (
        "Problems related to water supply, water leakage, "
        "plumbing, drainage and sewage."
    ),
    "C07": (
        "Problems related to student administration, ID cards, "
        "transcripts, certificates and documentation."
    ),
    "C08": (
        "Problems related to college fees, fee payments, "
        "scholarships, refunds and financial transactions."
    ),
    "C09": (
        "Problems related to campus security, theft, "
        "unauthorized access and personal safety."
    ),
    "C10": (
        "Other general campus complaints that do not clearly "
        "belong to any predefined complaint category."
    )
}


# Load model only once
_model = None
_category_embeddings = None


def get_model():
    """Load and reuse the Sentence Transformer model."""

    global _model

    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def get_category_embeddings():
    """Generate and cache category description embeddings."""

    global _category_embeddings

    if _category_embeddings is None:
        model = get_model()

        category_ids = list(CATEGORY_DESCRIPTIONS.keys())

        descriptions = [
            CATEGORY_DESCRIPTIONS[category_id]
            for category_id in category_ids
        ]

        embeddings = model.encode(
            descriptions,
            normalize_embeddings=True
        )

        _category_embeddings = {
            category_id: embedding
            for category_id, embedding
            in zip(category_ids, embeddings)
        }

    return _category_embeddings


def classify_complaint(title, description, location):
    """
    Classify a complaint using semantic similarity.

    Returns category, department and similarity-based
    confidence indicator.
    """

    if not all(
        isinstance(value, str) and value.strip()
        for value in [title, description, location]
    ):
        return {
            "category": CATEGORIES["C10"]["name"],
            "department": DEPARTMENTS["D10"],
            "confidence": 0.0
        }

    # Location is not used to decide complaint category.
    complaint_text = f"{title.strip()}. {description.strip()}"

    model = get_model()

    complaint_embedding = model.encode(
        [complaint_text],
        normalize_embeddings=True
    )

    category_embeddings = get_category_embeddings()

    category_ids = list(category_embeddings.keys())

    embeddings = [
        category_embeddings[category_id]
        for category_id in category_ids
    ]

    similarities = cosine_similarity(
        complaint_embedding,
        embeddings
    )[0]

    # Find the category with highest similarity
    best_index = similarities.argmax()

    best_category = category_ids[best_index]

    best_score = float(similarities[best_index])

    # Send uncertain complaints for manual review
    if best_score < CLASSIFICATION_THRESHOLD:
        return {
            "category": CATEGORIES["C10"]["name"],
            "department": DEPARTMENTS["D10"],
            "confidence": round(best_score, 3)
        }

    department_id = CATEGORY_TO_DEPARTMENT[best_category]

    return {
        "category": CATEGORIES[best_category]["name"],
        "department": DEPARTMENTS[department_id],
        "confidence": round(best_score, 3)
    }
