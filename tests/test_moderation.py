from app.agents.moderation import score_toxicity, score_quality


def test_score_toxicity_clean_text():
    assert score_toxicity("Great case writeup, thanks for sharing your protocol.") < 0.1


def test_score_toxicity_flags_toxic_markers():
    assert score_toxicity("This is malpractice and you are a scam artist!") >= 0.4


def test_score_toxicity_empty_text():
    assert score_toxicity("") == 0.0


def test_score_quality_rewards_substantive_text():
    short = score_quality("ok")
    long_text = score_quality(
        "This is a detailed clinical writeup with multiple sentences. "
        "It covers dosing, technique, and follow-up. It also discusses "
        "complication management and patient counseling in depth." * 3
    )
    assert long_text > short
