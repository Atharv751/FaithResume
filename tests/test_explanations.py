
from src.explanations import generate_explanation


def test_supported_claim_explanation():
    result = generate_explanation("supported", {})

    assert "supports this claim" in result
    assert "No inflation was detected" in result


def test_seniority_inflation_explanation():
    result = generate_explanation(
        "no_evidence",
        {"seniority": True}
    )

    assert "leadership" in result
    assert "No sufficiently relevant" in result


def test_number_inflation_explanation():
    result = generate_explanation(
        "no_evidence",
        {"number": ["40%"]}
    )

    assert "numerical information" in result
    assert "40%" in result


def test_multiple_inflation_explanations():
    result = generate_explanation(
        "no_evidence",
        {
            "seniority": True,
            "number": ["40%"]
        }
    )

    assert "leadership" in result
    assert "numerical information" in result
    assert "40%" in result


def test_insufficient_evidence_explanation():
    result = generate_explanation(
        "insufficient_evidence",
        {}
    )

    assert "does not sufficiently establish" in result
