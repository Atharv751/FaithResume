
import json
from pathlib import Path

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
)

from src.nli import NLIVerifier


DATA_PATH = Path("data/evidence_pairs.jsonl")

NLI_LABELS = [
    "entailment",
    "contradiction",
    "neutral",
]

VERDICT_LABELS = [
    "supported",
    "conflicting_evidence",
    "insufficient_evidence",
    "no_evidence",
]


def nli_to_verdict(label):
    """Convert a single NLI prediction into a baseline verdict."""

    mapping = {
        "entailment": "supported",
        "contradiction": "conflicting_evidence",
        "neutral": "insufficient_evidence",
    }

    return mapping[label]


def evaluate():

    verifier = NLIVerifier()

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    y_true_nli = []
    y_pred_nli = []

    y_true_verdict = []
    y_pred_verdict = []

    errors = []
    unrelated_conflicts = []

    print("\n" + "=" * 65)
    print("       FAITHRESUME - EVIDENCE VERIFICATION BASELINE")
    print("=" * 65)

    for item in records:

        evidence = item["evidence"]
        claim = item["claim"]

        expected_nli = item["expected_nli"]
        expected_verdict = item["expected_verdict"]

        result = verifier.verify(
            premise=evidence,
            hypothesis=claim
        )

        predicted_nli = result["label"]
        predicted_verdict = nli_to_verdict(predicted_nli)

        y_true_nli.append(expected_nli)
        y_pred_nli.append(predicted_nli)

        y_true_verdict.append(expected_verdict)
        y_pred_verdict.append(predicted_verdict)

        if predicted_nli != expected_nli:
            errors.append({
                "id": item["id"],
                "expected": expected_nli,
                "predicted": predicted_nli,
                "evidence": evidence,
                "claim": claim,
            })

        if (
            item["expected_relevance"] == "unrelated"
            and predicted_nli == "contradiction"
        ):
            unrelated_conflicts.append({
                "id": item["id"],
                "evidence": evidence,
                "claim": claim,
                "scores": result["scores"],
            })

        print(
            f"\n{item['id']} | "
            f"Expected: {expected_nli} | "
            f"Predicted: {predicted_nli}"
        )

        print(f"Evidence: {evidence}")
        print(f"Claim: {claim}")

        print(
            f"Expected verdict: {expected_verdict} | "
            f"Baseline verdict: {predicted_verdict}"
        )

    print("\n" + "=" * 65)
    print("NLI CLASSIFICATION RESULTS")
    print("=" * 65)

    print(classification_report(
        y_true_nli,
        y_pred_nli,
        labels=NLI_LABELS,
        zero_division=0
    ))

    print("NLI confusion matrix:")
    print(confusion_matrix(
        y_true_nli,
        y_pred_nli,
        labels=NLI_LABELS
    ))

    print("\n" + "=" * 65)
    print("BASELINE VERDICT RESULTS")
    print("=" * 65)

    print(classification_report(
        y_true_verdict,
        y_pred_verdict,
        labels=VERDICT_LABELS,
        zero_division=0
    ))

    print("\n" + "=" * 65)
    print("NLI MISCLASSIFICATIONS")
    print("=" * 65)

    if not errors:
        print("No NLI misclassifications.")
    else:
        for error in errors:
            print(f"\n{error['id']}")
            print(f"Expected: {error['expected']}")
            print(f"Predicted: {error['predicted']}")
            print(f"Evidence: {error['evidence']}")
            print(f"Claim: {error['claim']}")

    print("\n" + "=" * 65)
    print("UNRELATED EVIDENCE PREDICTED AS CONTRADICTION")
    print("=" * 65)

    if not unrelated_conflicts:
        print("No unrelated-evidence false conflict predictions.")
    else:
        for item in unrelated_conflicts:
            print(f"\n{item['id']}")
            print(f"Evidence: {item['evidence']}")
            print(f"Claim: {item['claim']}")
            print(f"NLI scores: {item['scores']}")

    print("\n" + "=" * 65)
    print(f"Total records evaluated: {len(records)}")
    print(f"NLI errors: {len(errors)}")
    print(
        "Unrelated evidence predicted as contradiction: "
        f"{len(unrelated_conflicts)}"
    )
    print("=" * 65)


if __name__ == "__main__":
    evaluate()
