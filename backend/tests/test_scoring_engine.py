import math

from app.services.ats.scoring_engine import ScoringEngine


def test_scoring_engine_handles_nan_and_none_inputs() -> None:
    engine = ScoringEngine()
    scores = engine.compute_scores(
        float("nan"),
        None,  # type: ignore[arg-type]
        0.8,
        0.7,
        0.6,
        0.9,
        0.5,
        0.5,
        0.8,
        0.9,
        0.8,
        0.7,
        0.7,
        0.8,
    )
    assert 0.0 <= scores["overall_score"] <= 100.0
    assert scores["keyword_score"] == 0.0
    assert scores["semantic_match_score"] == 0.0


def test_scoring_engine_falls_back_when_custom_weights_sum_to_zero() -> None:
    engine = ScoringEngine(custom_weights={"keyword_score": 0.0, "skills_score": -1.0})
    assert math.isclose(sum(engine.weights.values()), 1.0, rel_tol=1e-9)
    assert engine.weights["keyword_score"] > 0.0
