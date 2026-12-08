
import re

from src.explanations import generate_explanation
from src.claims import extract_claims
from src.evidence import EvidenceMatcher
from src.nli import NLIVerifier
from src.rules import detect_inflation


NEGATION_PATTERN = re.compile(
    r"\b(?:not|never|no|without|didn't|doesn't|"
    r"don't|wasn't|weren't|isn't|aren't|cannot|can't)\b",
    re.IGNORECASE
)


def has_explicit_negation_conflict(evidence, claim):
    """
    Identify an explicit negation mismatch between related statements.

    This is a conservative safeguard, not a general contradiction detector.
    """
    evidence_negated = bool(NEGATION_PATTERN.search(evidence))
    claim_negated = bool(NEGATION_PATTERN.search(claim))

    return evidence_negated != claim_negated


class FaithResumePipeline:
    """
    Integrates claim extraction, evidence retrieval,
    NLI verification, and inflation detection.
    """

    def __init__(self, evidence_matcher=None, nli_verifier=None):
        self.evidence_matcher = evidence_matcher or EvidenceMatcher()
        self.nli_verifier = nli_verifier or NLIVerifier()

    def process(self, source_text, rewritten_text):
        """Analyse rewritten resume claims against the original."""

        if not source_text or not source_text.strip():
            raise ValueError("Original resume cannot be empty.")

        if not rewritten_text or not rewritten_text.strip():
            raise ValueError("Rewritten resume cannot be empty.")

        claims = extract_claims(rewritten_text)

        evidence_results = self.evidence_matcher.match_claims(
            claims,
            source_text
        )

        claim_reports = []

        for claim in claims:
            retrieved_matches = evidence_results.get(claim, [])
            verified_evidence = []

            for match in retrieved_matches:
                evidence = match.get("evidence")

                if not evidence:
                    continue

                nli_result = self.nli_verifier.verify(
                    premise=evidence,
                    hypothesis=claim
                )

                verified_evidence.append({
                    "evidence": evidence,
                    "similarity": match.get("similarity"),
                    "nli_label": nli_result["label"],
                    "nli_scores": nli_result["scores"]
                })

            supporting_evidence = [
                item for item in verified_evidence
                if item["nli_label"] == "entailment"
            ]

            explicit_conflicts = [
                item for item in verified_evidence
                if (
                    item["nli_label"] == "contradiction"
                    and has_explicit_negation_conflict(
                        item["evidence"],
                        claim
                    )
                )
            ]

            # A conflict between supporting and explicitly
            # contradictory evidence requires human review.
            if supporting_evidence and explicit_conflicts:
                verdict = "conflicting_evidence"

            elif supporting_evidence:
                verdict = "supported"

            elif explicit_conflicts:
                verdict = "conflicting_evidence"

            elif verified_evidence:
                # Do not treat an NLI contradiction by itself
                # as proof that two statements are incompatible.
                verdict = "insufficient_evidence"

            else:
                verdict = "no_evidence"

            top_ranked_evidence = (
                verified_evidence[0]
                if verified_evidence
                else None
            )

            best_evidence = (
                max(
                    supporting_evidence,
                    key=lambda item: item["nli_scores"].get(
                        "entailment", 0.0
                    )
                )
                if supporting_evidence
                else top_ranked_evidence
            )

            relevant_source = " ".join(
                dict.fromkeys(
                    item["evidence"]
                    for item in verified_evidence
                    if item.get("evidence")
                )
            )

            if relevant_source:
                inflation_results = detect_inflation(
                    relevant_source,
                    claim
                )
            else:
                inflation_results = {
                    "seniority": False,
                    "scope": [],
                    "number": [],
                    "tool": [],
                    "impact": []
                }

            inflation_flags = {
                category: value
                for category, value in inflation_results.items()
                if value
            }

            explanation = generate_explanation(
                verdict,
                inflation_flags
            )

            claim_reports.append({
                "claim": claim,
                "verdict": verdict,
                "evidence": verified_evidence,
                "top_ranked_evidence": top_ranked_evidence,
                "best_evidence": best_evidence,
                "inflation_detected": bool(inflation_flags),
                "inflation_flags": inflation_flags,
                "explanation": explanation
            })

        return {
            "total_claims": len(claim_reports),
            "claims": claim_reports
        }
