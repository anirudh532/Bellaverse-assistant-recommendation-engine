"""
Seed data generator for the Bellaverse AI-3 demo.

Populates: specialties, doctors, forum posts + comments (with a mix of
agreeing/differing/toxic comments so the Forum Assistant has something
real to summarize), articles, clinical cases, synthetic interactions +
feedback, moderation flags, and trains the ML re-ranker on the resulting
interaction data.

Runs synchronously in a background thread (see app/routers/seed.py) and
reports progress via app/seed_progress.py for the Next.js "Seed Database"
button to poll.
"""
import random
from datetime import datetime, timedelta

from faker import Faker

from app.database import session_scope, init_pgvector_extension, create_all_tables
from app import seed_progress
from app.models import (
    Specialty, Doctor, ForumPost, Comment, Article, ClinicalCase,
    Interaction, InteractionType, ContentType, RecommendationFeedback,
    FeedbackType, ModerationFlag, ModerationStatus, ForumSummary, RecommendationLog,
)
from app.agents.embeddings import embed_text
from app.agents.content_understanding import classify_topics
from app.agents.moderation import score_toxicity, moderation_status_for_score, score_quality
from app.agents import rules
from app.ml import ranker as ml_ranker
from app.seed.content_bank import SPECIALTIES, FORUM_POSTS, COMMENT_TEMPLATES, ARTICLES, CLINICAL_CASES

fake = Faker()

N_DOCTORS = 32
INTEREST_POOL = [
    "botulinum_toxin", "dermal_fillers", "laser_treatments", "thread_lifts",
    "skincare", "body_contouring", "patient_safety", "practice_management",
    "regenerative_medicine", "hair_restoration",
]
CONTENT_PREF_POOL = ["forum_post", "article", "clinical_case"]


def _clear_all(db):
    # Children before parents to respect foreign key constraints.
    for model in [
        RecommendationLog, ForumSummary, Interaction, RecommendationFeedback,
        ModerationFlag, Comment, ForumPost, Article, ClinicalCase, Doctor, Specialty,
    ]:
        db.query(model).delete()
    db.commit()


def run_seed():
    seed_progress.reset()
    init_pgvector_extension()
    create_all_tables()

    with session_scope() as db:
        seed_progress.update("clearing", 2, "Clearing existing data")
        _clear_all(db)

        seed_progress.update("specialties", 5, "Creating specialties")
        specialties = []
        for name, desc in SPECIALTIES:
            s = Specialty(name=name, description=desc)
            db.add(s)
            specialties.append(s)
        db.flush()

        seed_progress.update("doctors", 10, f"Creating {N_DOCTORS} doctor profiles")
        doctors = []
        for i in range(N_DOCTORS):
            interests = random.sample(INTEREST_POOL, k=random.randint(2, 4))
            content_prefs = random.sample(CONTENT_PREF_POOL, k=random.randint(1, 3))
            d = Doctor(
                name=f"Dr. {fake.first_name()} {fake.last_name()}",
                email=fake.unique.email(),
                practice_type=random.choice(["solo_clinic", "group_practice", "hospital"]),
                registration_no=f"MED-{fake.unique.random_number(digits=6, fix_len=True)}",
                years_experience=random.randint(1, 30),
                specialty_id=random.choice(specialties).id,
                interests=interests,
                content_preferences=content_prefs,
                authority_score=round(random.uniform(0.3, 0.95), 2),
                avatar_seed=fake.user_name(),
            )
            db.add(d)
            doctors.append(d)
        db.flush()

        seed_progress.update("forum_posts", 20, "Creating forum posts")
        posts = []
        now = datetime.utcnow()
        for i, tmpl in enumerate(FORUM_POSTS):
            author = random.choice(doctors)
            created_at = now - timedelta(days=random.randint(0, 60), hours=random.randint(0, 23))
            tags = classify_topics(tmpl["title"] + " " + tmpl["body"])
            toxicity = score_toxicity(tmpl["body"])
            post = ForumPost(
                title=tmpl["title"],
                body=tmpl["body"],
                author_id=author.id,
                specialty_id=author.specialty_id,
                tags=tags,
                quality_score=score_quality(tmpl["body"]),
                toxicity_score=toxicity,
                moderation_status=moderation_status_for_score(toxicity),
                created_at=created_at,
                updated_at=created_at,
            )
            db.add(post)
            posts.append(post)
        db.flush()

        seed_progress.update("comments", 30, "Generating comment threads")
        for post in posts:
            n_comments = random.randint(3, 14)
            commenters = random.sample(doctors, k=min(n_comments, len(doctors)))
            for j, commenter in enumerate(commenters):
                roll = random.random()
                if roll < 0.55:
                    body = random.choice(COMMENT_TEMPLATES["agree"])
                elif roll < 0.85:
                    body = random.choice(COMMENT_TEMPLATES["differ"])
                elif roll < 0.95:
                    body = random.choice(COMMENT_TEMPLATES["question"])
                else:
                    body = random.choice(COMMENT_TEMPLATES["toxic"])
                toxicity = score_toxicity(body)
                comment = Comment(
                    post_id=post.id,
                    author_id=commenter.id,
                    body=body,
                    toxicity_score=toxicity,
                    moderation_status=moderation_status_for_score(toxicity),
                    created_at=post.created_at + timedelta(hours=j + 1, minutes=random.randint(0, 59)),
                )
                db.add(comment)
                if toxicity >= 0.4:
                    db.add(ModerationFlag(
                        content_type=ContentType.forum_post,
                        content_id=post.id,
                        reason="Toxic/polarizing comment detected in thread",
                        toxicity_score=toxicity,
                        status=ModerationStatus.pending_review,
                    ))
        db.flush()

        seed_progress.update("articles", 45, "Creating educational articles")
        articles = []
        for tmpl in ARTICLES:
            specialty = random.choice(specialties)
            a = Article(
                title=tmpl["title"],
                body=tmpl["body"],
                specialty_id=specialty.id,
                tags=tmpl["tags"],
                quality_score=round(random.uniform(0.6, 0.95), 2),
                published_at=now - timedelta(days=random.randint(0, 90)),
            )
            db.add(a)
            articles.append(a)
        db.flush()

        seed_progress.update("clinical_cases", 55, "Creating clinical cases")
        cases = []
        for tmpl in CLINICAL_CASES:
            specialty = random.choice(specialties)
            c = ClinicalCase(
                title=tmpl["title"],
                description=tmpl["description"],
                specialty_id=specialty.id,
                tags=tmpl["tags"],
                outcome_summary=tmpl["outcome_summary"],
                quality_score=round(random.uniform(0.6, 0.95), 2),
                published_at=now - timedelta(days=random.randint(0, 90)),
            )
            db.add(c)
            cases.append(c)
        db.flush()

        seed_progress.update("embeddings", 65, "Computing content embeddings")
        for post in posts:
            post.embedding = embed_text(post.title + " " + post.body)
        for a in articles:
            a.embedding = embed_text(a.title + " " + a.body)
        for c in cases:
            c.embedding = embed_text(c.title + " " + c.description)
        db.flush()

        seed_progress.update("interactions", 75, "Simulating doctor activity & interactions")
        all_content = (
            [(ContentType.forum_post, p) for p in posts]
            + [(ContentType.article, a) for a in articles]
            + [(ContentType.clinical_case, c) for c in cases]
        )
        interaction_choices = [
            (InteractionType.view, 0.45), (InteractionType.click, 0.2),
            (InteractionType.like, 0.15), (InteractionType.save, 0.1),
            (InteractionType.comment, 0.05), (InteractionType.share, 0.05),
        ]
        for doctor in doctors:
            # Bias interactions towards content whose tags overlap the doctor's
            # declared interests, so there's real learnable signal for the ML ranker.
            weighted_content = []
            for ctype, obj in all_content:
                tags = getattr(obj, "tags", []) or []
                overlap = len(set(tags) & set(doctor.interests))
                weight = 1 + overlap * 3
                weighted_content.extend([(ctype, obj)] * weight)

            n_interactions = random.randint(8, 25)
            sample_size = min(n_interactions, len(weighted_content))
            chosen = random.sample(weighted_content, k=sample_size) if sample_size else []
            for ctype, obj in chosen:
                itype = random.choices(
                    [c[0] for c in interaction_choices],
                    weights=[c[1] for c in interaction_choices],
                )[0]
                db.add(Interaction(
                    doctor_id=doctor.id,
                    content_type=ctype,
                    content_id=obj.id,
                    interaction_type=itype,
                    created_at=now - timedelta(days=random.randint(0, 45)),
                ))

            # A handful of explicit feedback signals per doctor
            for _ in range(random.randint(0, 3)):
                ctype, obj = random.choice(all_content)
                fb_type = random.choices(
                    [FeedbackType.more_like_this, FeedbackType.less_like_this], weights=[0.7, 0.3]
                )[0]
                db.add(RecommendationFeedback(
                    doctor_id=doctor.id, content_type=ctype, content_id=obj.id, feedback=fb_type,
                ))
        db.flush()

        seed_progress.update("summaries", 88, "Generating initial Forum Assistant summaries")
        _generate_initial_summaries(db, posts[:5])

        seed_progress.update("ml_training", 94, "Training the recommendation ML re-ranker")
        metrics = _train_ranker(db)

    seed_progress.finish(
        f"Seeded {len(specialties)} specialties, {N_DOCTORS} doctors, {len(posts)} posts, "
        f"{len(articles)} articles, {len(cases)} clinical cases. "
        f"ML ranker: {metrics.get('model_type')} (n={metrics.get('n_samples')}, "
        f"auc={metrics.get('auc')})."
    )


def _generate_initial_summaries(db, posts):
    from app.dag_forum import get_or_generate_summary
    for post in posts:
        try:
            get_or_generate_summary(post.id)
        except Exception:
            # Non-fatal: summaries can still be generated lazily on first view.
            pass


def _train_ranker(db):
    """Builds a (feature_vector, label) training set from seeded Interactions
    and RecommendationFeedback, then trains+persists the ML ranker."""
    from app.models import Doctor as DoctorModel
    from app.agents.recommender import _fetch_content, _engagement_stats

    positive_types = {InteractionType.like, InteractionType.save, InteractionType.comment, InteractionType.share}

    rows = db.query(Interaction).all()
    doctor_cache = {d.id: d for d in db.query(DoctorModel).all()}

    X, y = [], []
    max_engagement = 1.0
    engagement_cache = {}

    for row in rows:
        content = _fetch_content(db, row.content_type, row.content_id)
        if content is None or getattr(content, "embedding", None) is None:
            continue
        doctor = doctor_cache.get(row.doctor_id)
        if doctor is None:
            continue

        key = (row.content_type, row.content_id)
        if key not in engagement_cache:
            engagement_cache[key] = _engagement_stats(db, row.content_type, row.content_id)
        eng = engagement_cache[key]
        max_engagement = max(max_engagement, eng)

        doctor_interest_embedding = embed_text(", ".join(doctor.interests)) if doctor.interests else None
        feats = {
            "declared_match": rules.declared_match(doctor.interests or [], getattr(content, "tags", []) or []),
            "behavioral_relevance": rules.behavioral_relevance(doctor_interest_embedding, content.embedding),
            "recency_velocity": rules.recency_velocity(
                getattr(content, "published_at", None) or getattr(content, "created_at", None), eng, max_engagement
            ),
            "engagement_quality": rules.engagement_quality(eng, max_engagement),
            "authority": rules.authority(getattr(doctor, "authority_score", 0.5)),
            "diversity": 1.0,
            "safety_penalty": rules.safety_penalty(
                getattr(content, "toxicity_score", 0.0) or 0.0, False
            ),
        }
        X.append(rules.feature_vector(feats))
        y.append(1 if row.interaction_type in positive_types else 0)

    for fb in db.query(RecommendationFeedback).all():
        content = _fetch_content(db, fb.content_type, fb.content_id)
        doctor = doctor_cache.get(fb.doctor_id)
        if content is None or doctor is None or getattr(content, "embedding", None) is None:
            continue
        doctor_interest_embedding = embed_text(", ".join(doctor.interests)) if doctor.interests else None
        feats = {
            "declared_match": rules.declared_match(doctor.interests or [], getattr(content, "tags", []) or []),
            "behavioral_relevance": rules.behavioral_relevance(doctor_interest_embedding, content.embedding),
            "recency_velocity": 0.5,
            "engagement_quality": 0.5,
            "authority": rules.authority(getattr(doctor, "authority_score", 0.5)),
            "diversity": 1.0,
            "safety_penalty": rules.safety_penalty(getattr(content, "toxicity_score", 0.0) or 0.0, False),
        }
        X.append(rules.feature_vector(feats))
        y.append(1 if fb.feedback == FeedbackType.more_like_this else 0)

    if not X:
        return {"model_type": "none", "n_samples": 0, "auc": None}

    return ml_ranker.train_and_save(X, y)


if __name__ == "__main__":
    run_seed()
