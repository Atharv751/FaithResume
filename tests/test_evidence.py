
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


def test_skills_section_is_excluded():
    matcher = EvidenceMatcher()

    source = (
        "SKILLS\n"
        "• Python\n"
        "• SQL\n"
        "• Tableau\n"
        "PROJECTS\n"
        "• Developed a dashboard using Python."
    )

    evidence = matcher.split_sentences(source)

    assert len(evidence) == 1
    assert "Developed a dashboard" in evidence[0]


def test_technical_skills_section_is_excluded():
    matcher = EvidenceMatcher()

    source = (
        "TECHNICAL SKILLS\n"
        "• Python\n"
        "• Machine Learning\n"
        "EXPERIENCE\n"
        "• Built a machine learning application."
    )

    evidence = matcher.split_sentences(source)

    assert len(evidence) == 1
    assert "Built a machine learning application" in evidence[0]


def test_wrapped_bullet_is_one_evidence_unit():
    matcher = EvidenceMatcher()

    source = (
        "• Developed a web application using Python\n"
        "  and integrated a SQL database."
    )

    evidence = matcher.split_sentences(source)

    assert len(evidence) == 1
    assert "Developed a web application" in evidence[0]
    assert "integrated a SQL database" in evidence[0]


def test_separate_bullets_remain_separate():
    matcher = EvidenceMatcher()

    source = (
        "• Developed a Python application.\n"
        "• Designed a responsive dashboard."
    )

    evidence = matcher.split_sentences(source)

    assert len(evidence) == 2


def test_duplicate_evidence_is_removed():
    matcher = EvidenceMatcher()

    source = (
        "• Developed a Python application.\n"
        "• Developed a Python application."
    )

    evidence = matcher.split_sentences(source)

    assert len(evidence) == 1
