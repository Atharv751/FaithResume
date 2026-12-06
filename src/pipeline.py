from src.explanations import generate_explanation
from src.claims import extract_claims
from src.evidence import EvidenceMatcher
from src.nli import NLIVerifier
from src.rules import detect_inflation


class FaithResumePipeline:
    """
    Integrates claim extraction, evidence retrieval,
    NLI verification, and inflation detection.
    """

    def __init__(
        self,
        evidence_matcher=None,
        nli_verifier=None
    ):
        # Load each model once, not once per claim.
        self.evidence_matcher = (
            evidence_matcher or EvidenceMatcher()
        )

        self.nli_verifier = (
            nli_verifier or NLIVerifier()
        )

    def process(self, source_text, rewritten_text):
        """
        Analyse a rewritten resume against the original.

        Returns a claim-level verification report.
        """

        if not source_text or not source_text.strip():
            raise ValueError("Original resume cannot be empty.")

        if not rewritten_text or not rewritten_text.strip():
            raise ValueError("Rewritten resume cannot be empty.")

        # Step 1: Extract atomic claims.
        claims = extract_claims(rewritten_text)

        # Step 2: Retrieve relevant source evidence.
        evidence_results = self.evidence_matcher.match_claims(
            claims,
            source_text
        )

        claim_reports = []

        for claim in claims:

            retrieved_matches = evidence_results.get(
                claim, []
            )

            verified_evidence = []

            # Step 3: Verify each retrieved evidence sentence.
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
                    "similarity": match["similarity"],
                    "nli_label": nli_result["label"],
                    "nli_scores": nli_result["scores"]
                })

            # Step 4: Determine a conservative claim-level verdict.
            labels = [
                item["nli_label"]
                for item in verified_evidence
            ]

            if "entailment" in labels:
                verdict = "supported"

            elif labels and all(
                label == "contradiction"
                for label in labels
            ):
                verdict = "conflicting_evidence"

            elif verified_evidence:
                verdict = "insufficient_evidence"

            else:
                verdict = "no_evidence"

            # Step 5: Detect inflation for this individual claim.
            inflation_results = detect_inflation(
                source_text,
                claim
            )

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
                "inflation_detected": bool(inflation_flags),
                "inflation_flags": inflation_flags,
                "explanation": explanation
            })

        return {
            "total_claims": len(claim_reports),
            "claims": claim_reports
        }


if __name__ == "__main__":

    original_resume = (
        "Developed a Python application for automating data cleaning. "
        "Worked with SQL databases to organize customer information. "
        "Collaborated with three developers on the project."
    )

    rewritten_resume = (
        "Developed a Python application. "
        "Automated data cleaning. "
        "Led a team of ten engineers. "
        "Reduced processing time by 40%."
    )

    print("Starting FaithResume pipeline...")

    pipeline = FaithResumePipeline()

    report = pipeline.process(
        original_resume,
        rewritten_resume
    )

    print("\nFAITHRESUME ANALYSIS REPORT")
    print("=" * 60)

    print(f"Total claims: {report['total_claims']}")

    for item in report["claims"]:

        print(f"\nClaim: {item['claim']}")
        print(f"Verdict: {item['verdict']}")
        print(f"Explanation: {item['explanation']}")
        print(
            f"Inflation detected: "
            f"{item['inflation_detected']}"
        )

        if item["inflation_flags"]:
            print(f"Inflation flags: {item['inflation_flags']}")

        for evidence in item["evidence"]:
            print(f"Evidence: {evidence['evidence']}")
            print(f"Similarity: {evidence['similarity']}")
            print(f"NLI: {evidence['nli_label']}")
            print(f"NLI scores: {evidence['nli_scores']}")

        if not item["evidence"]:
            print("No supporting evidence retrieved.")

        print("-" * 60)
