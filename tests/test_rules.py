
from src.rules import detect_inflation


def test_seniority_inflation():
    result = detect_inflation(
        "Helped the team build a website",
        "Led the team that built a website"
    )

    assert result["seniority"] is True


def test_number_inflation():
    result = detect_inflation(
        "Processed 500 records",
        "Processed 5000 records"
    )

    assert "5000" in result["number"]


def test_tool_inflation():
    result = detect_inflation(
        "Built a REST API using Python",
        "Built a REST API using Python and Docker"
    )

    assert "docker" in result["tool"]


def test_scope_inflation():
    result = detect_inflation(
        "Built an application for students",
        "Built an enterprise-grade platform for students"
    )

    assert "enterprise-grade" in result["scope"]


def test_impact_inflation():
    result = detect_inflation(
        "Created a search feature",
        "Created a search feature that increased user engagement"
    )

    assert "increased user engagement" in result["impact"]


def test_faithful_rewrite():
    result = detect_inflation(
        "Developed a Python script to automate data cleaning",
        "Built a Python-based data cleaning automation script"
    )

    assert not any(result.values())

def test_neutral_verbs_do_not_trigger_seniority():
    result = detect_inflation(
        "Created a personal website",
        "Designed and developed a personal website"
    )
    assert result["seniority"] is False

def test_calendar_year_is_not_invented_metric():
    result = detect_inflation(
        "Presented at Youth Ideathon at IIT Delhi",
        "Presented at Youth Ideathon 2025 at IIT Delhi"
    )

    assert "2025" not in result["number"]


def test_percentage_is_still_detected_as_invented_metric():
    result = detect_inflation(
        "Improved task completion time",
        "Improved task completion time by 20%"
    )

    assert "20%" in result["number"]