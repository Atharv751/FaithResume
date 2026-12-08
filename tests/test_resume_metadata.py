
from src.claims import extract_claims
from src.rules import normalise_numbers, invented_numbers


def test_contact_information_is_not_a_claim():
    resume = """
    Atharv Kumar | 8595966933 | Gmail | LinkedIn | GitHub
    EDUCATION
    B.Tech, Computer Science Engineering — Manipal University Jaipur
    • Developed a Python application.
    """

    claims = extract_claims(resume)

    assert len(claims) == 1
    assert "Developed a Python application" in claims[0]
    assert "8595966933" not in str(claims)


def test_employment_dates_are_not_claims():
    resume = """
    AI Engineer Intern — Ciena India Pvt. Ltd.
    18 May 2026 – 24 July 2026 | Offline
    • Configured and tested the Llama-based navigation system.
    """

    claims = extract_claims(resume)

    assert len(claims) == 1
    assert "Configured and tested" in claims[0]


def test_phone_numbers_are_ignored_by_number_detector():
    numbers = normalise_numbers(
        "Atharv Kumar | 8595966933 | improved accuracy by 35%"
    )

    assert "8595966933" not in numbers
    assert "35%" in numbers


def test_dates_are_ignored_by_number_detector():
    numbers = normalise_numbers(
        "Internship: 18 May 2026 – 24 July 2026"
    )

    assert numbers == set()


def test_real_inflated_metrics_are_still_detected():
    invented = invented_numbers(
        "Developed a Python application.",
        "Improved accuracy by 35% and reduced processing time by 40%."
    )

    assert "35%" in invented
    assert "40%" in invented
