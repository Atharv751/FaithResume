
from src.claims import extract_claims


def test_multiple_independent_actions():
    result = extract_claims(
        "Managed a team of 5 engineers, built a Python application, "
        "and improved performance by 30%."
    )

    assert len(result) == 3
    assert "Managed a team of 5 engineers" in result
    assert "Built a Python application" in result
    assert "Improved performance by 30%" in result


def test_shared_object_actions():
    result = extract_claims(
        "Built and deployed a Python application."
    )

    assert len(result) == 1
    assert "Built and deployed a Python application" in result[0]


def test_semicolon_separation():
    result = extract_claims(
        "Developed a dashboard; deployed it on AWS."
    )

    assert len(result) == 2


def test_single_action():
    result = extract_claims("Designed a website.")

    assert len(result) == 1
    assert result[0] == "Designed a website"


def test_empty_input():
    assert extract_claims("") == []
    assert extract_claims("   ") == []


def test_no_trailing_comma():
    result = extract_claims(
        "Managed a team, built an application, and improved performance."
    )

    assert all(not claim.endswith(",") for claim in result)


def test_two_separate_business_outcomes():
    result = extract_claims(
        "Increased revenue by 20% and reduced costs by 15%."
    )

    assert len(result) == 2


def test_tool_list_stays_together():
    result = extract_claims(
        "Built dashboards using Python, SQL and Tableau."
    )

    assert len(result) == 1


def test_team_and_project_numbers_stay_together():
    result = extract_claims(
        "Led a team of 8 engineers across 3 projects."
    )

    assert len(result) == 1


def test_api_deployment_sentence():
    result = extract_claims(
        "Developed a Python API and deployed it on AWS."
    )

    assert len(result) == 1


def test_wrapped_bullet_stays_together():
    result = extract_claims(
        "• Developed a web application using Python\n"
        "  and integrated a SQL database."
    )

    assert len(result) == 1
    assert "Developed a web application" in result[0]
    assert "integrated a SQL database" in result[0]


def test_separate_bullets_remain_separate():
    result = extract_claims(
        "• Developed a Python application.\n"
        "• Designed a responsive dashboard."
    )

    assert len(result) == 2


def test_skills_section_is_not_extracted_as_claims():
    result = extract_claims(
        "SKILLS\n"
        "• Python\n"
        "• SQL\n"
        "• Tableau"
    )

    assert result == []


def test_contact_and_date_metadata_are_ignored():
    result = extract_claims(
        "WORK EXPERIENCE\n"
        "January 2024 - December 2025\n"
        "person@example.com\n"
        "• Developed a Python application."
    )

    assert len(result) == 1
    assert "Developed a Python application" in result[0]


def test_unbulleted_achievement_is_extracted():
    result = extract_claims(
        "PROJECTS\n"
        "Developed a dashboard using Python and SQL."
    )

    assert len(result) == 1


def test_duplicate_claims_are_removed():
    result = extract_claims(
        "• Developed a Python application.\n"
        "• Developed a Python application."
    )

    assert len(result) == 1
