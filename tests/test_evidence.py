
from src.evidence import EvidenceMatcher


def test_sentence_splitting():
    matcher = EvidenceMatcher()

    text = (
        "Developed a Python application. "
        "Worked with SQL databases."
    )

    sentences = matcher.split_sentences(text)

    assert len(sentences) == 2


def test_empty_source():
    matcher = EvidenceMatcher()

    result = matcher.match_claims(
        ["Built a Python application"],
        ""
    )

    assert result == {
        "Built a Python application": []
    }


def test_evidence_matching_returns_claim():
    matcher = EvidenceMatcher()

    source = (
        "Developed a Python application for data cleaning. "
        "Worked with SQL databases."
    )

    result = matcher.match_claims(
        ["Developed a Python application"],
        source,
        top_k=2
    )

    assert "Developed a Python application" in result
    assert len(result["Developed a Python application"]) > 0


def test_unrelated_claim_has_no_relevant_evidence():
    matcher = EvidenceMatcher(threshold=0.99)

    source = "Developed a Python application."

    result = matcher.match_claims(
        ["Led a team of ten engineers"],
        source
    )

    matches = result["Led a team of ten engineers"]

    assert len(matches) == 1
    assert matches[0]["evidence"] is None
