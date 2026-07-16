"""
Area C1/C4: topic classification & tagging for the aesthetic-clinic domain.

Keyword-taxonomy classifier (fast, deterministic, zero API cost). Good
enough for a PoC to tag seeded/created content; can be swapped for an
embedding-based or LLM-based classifier later.
"""
from typing import List

TOPIC_TAXONOMY = {
    "botulinum_toxin": ["botox", "botulinum", "dysport", "xeomin", "jeuveau"],
    "dermal_fillers": ["filler", "hyaluronic acid", "juvederm", "restylane", "sculptra"],
    "laser_treatments": ["laser", "ipl", "co2 laser", "fraxel", "resurfacing"],
    "thread_lifts": ["pdo thread", "thread lift", "barbed thread"],
    "skincare": ["skincare", "retinol", "chemical peel", "microneedling", "exosome"],
    "body_contouring": ["coolsculpting", "body contouring", "cryolipolysis", "emsculpt"],
    "patient_safety": ["adverse event", "necrosis", "complication", "informed consent", "vascular occlusion"],
    "practice_management": ["clinic operations", "patient retention", "pricing", "marketing", "compliance"],
    "regenerative_medicine": ["prp", "stem cell", "regenerative", "growth factor"],
    "hair_restoration": ["hair transplant", "prp hair", "minoxidil", "finasteride"],
}


def classify_topics(text: str, max_tags: int = 4) -> List[str]:
    lowered = (text or "").lower()
    scores = {}
    for topic, keywords in TOPIC_TAXONOMY.items():
        hits = sum(1 for kw in keywords if kw in lowered)
        if hits:
            scores[topic] = hits
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    tags = [t for t, _ in ranked[:max_tags]]
    return tags or ["general_aesthetics"]


def extract_clinical_entities(text: str) -> List[str]:
    """Very small clinical-entity extractor: flags recognized treatment
    names/entities mentioned in the text (Area C1)."""
    lowered = (text or "").lower()
    found = []
    for keywords in TOPIC_TAXONOMY.values():
        for kw in keywords:
            if kw in lowered and kw not in found:
                found.append(kw)
    return found
