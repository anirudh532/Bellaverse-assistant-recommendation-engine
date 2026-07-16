from app.agents import rules


def test_declared_match_full_overlap():
    assert rules.declared_match(["botulinum_toxin", "skincare"], ["botulinum_toxin"]) == 1.0


def test_declared_match_no_overlap():
    assert rules.declared_match(["skincare"], ["hair_restoration"]) == 0.0


def test_declared_match_empty_inputs():
    assert rules.declared_match([], ["skincare"]) == 0.0
    assert rules.declared_match(["skincare"], []) == 0.0


def test_behavioral_relevance_identical_vectors():
    vec = [1.0, 0.0, 0.0]
    assert rules.behavioral_relevance(vec, vec) == 1.0


def test_behavioral_relevance_none_inputs():
    assert rules.behavioral_relevance(None, [1.0, 0.0]) == 0.0


def test_safety_penalty_pending_review_floors_penalty():
    assert rules.safety_penalty(0.1, moderation_pending=True) >= 0.5


def test_combine_rules_score_in_bounds():
    feats = {
        "declared_match": 1.0, "behavioral_relevance": 1.0, "recency_velocity": 1.0,
        "engagement_quality": 1.0, "authority": 1.0, "diversity": 1.0, "safety_penalty": 0.0,
    }
    score = rules.combine_rules_score(feats)
    assert 0.0 <= score <= 1.0


def test_combine_rules_score_penalized_by_safety():
    base_feats = {
        "declared_match": 0.8, "behavioral_relevance": 0.8, "recency_velocity": 0.8,
        "engagement_quality": 0.8, "authority": 0.8, "diversity": 0.8, "safety_penalty": 0.0,
    }
    penalized_feats = {**base_feats, "safety_penalty": 1.0}
    assert rules.combine_rules_score(penalized_feats) < rules.combine_rules_score(base_feats)


def test_feature_vector_order_matches_feature_names():
    feats = {name: float(i) for i, name in enumerate(rules.FEATURE_NAMES)}
    assert rules.feature_vector(feats) == [float(i) for i in range(len(rules.FEATURE_NAMES))]
