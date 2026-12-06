
INFLATION_EXPLANATIONS = {
    "seniority": (
        "The rewritten claim uses stronger leadership or "
        "responsibility language than the original resume establishes."
    ),
    "scope": (
        "The rewritten claim suggests a broader scale of work "
        "than the original resume establishes."
    ),
    "number": (
        "The rewritten claim introduces numerical information "
        "that was not found in the original resume."
    ),
    "tool": (
        "The rewritten claim mentions a technical tool or "
        "technology that was not found in the original resume."
    ),
    "impact": (
        "The rewritten claim introduces an outcome or business "
        "impact that was not established by the original resume."
    )
}


def explain_verdict(verdict):
    explanations = {
        "supported": (
            "The retrieved source evidence supports this claim."
        ),
        "insufficient_evidence": (
            "Related source information was found, but it does "
            "not sufficiently establish this claim."
        ),
        "no_evidence": (
            "No sufficiently relevant supporting evidence was "
            "retrieved from the original resume."
        ),
        "conflicting_evidence": (
            "The retrieved evidence appears to conflict with "
            "this claim and requires human review."
        )
    }

    return explanations.get(
        verdict,
        "The claim requires further review."
    )


def generate_explanation(verdict, inflation_flags):
    """
    Generate a human-readable explanation from pipeline findings.
    """

    explanation_parts = [explain_verdict(verdict)]

    if inflation_flags:
        for category, detected_values in inflation_flags.items():

            category_explanation = INFLATION_EXPLANATIONS.get(
                category
            )

            if category_explanation:
                explanation_parts.append(category_explanation)

            if isinstance(detected_values, list):
                values = ", ".join(detected_values)
                explanation_parts.append(
                    f"Detected additions: {values}."
                )

    elif verdict == "supported":
        explanation_parts.append(
            "No inflation was detected by the current rule-based checks."
        )

    return " ".join(explanation_parts)
