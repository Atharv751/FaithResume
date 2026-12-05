
import json
from pathlib import Path

from sklearn.metrics import (
    precision_recall_fscore_support,
    classification_report
)

from src.rules import detect_inflation


DATA_PATH = Path("data/pairs.jsonl")

CATEGORIES = [
    "seniority",
    "scope",
    "number",
    "tool",
    "impact"
]


def evaluate():

    y_true = []
    y_pred = []
    errors = []

    with open(DATA_PATH, "r", encoding="utf-8") as file:

        for line in file:

            if not line.strip():
                continue

            item = json.loads(line)

            source = item["source"]
            rewrite = item["rewrite"]

            actual_labels = set(item["gold_labels"])

            findings = detect_inflation(source, rewrite)

            predicted_labels = {
                label
                for label, result in findings.items()
                if bool(result)
            }
            false_positives = predicted_labels - actual_labels
            false_negatives = actual_labels - predicted_labels

            if false_positives or false_negatives:
                errors.append({
                    "id": item["id"],
                    "source": source,
                    "rewrite": rewrite,
                    "false_positives": sorted(false_positives),
                    "false_negatives": sorted(false_negatives)
                })

            y_true.append([
                int(label in actual_labels)
                for label in CATEGORIES
            ])

            y_pred.append([
                int(label in predicted_labels)
                for label in CATEGORIES
            ])

    precision, recall, f1, support = (
        precision_recall_fscore_support(
            y_true,
            y_pred,
            average=None,
            zero_division=0
        )
    )

    print("\n" + "=" * 65)
    print("       FAITHRESUME - RULE-BASED BASELINE EVALUATION")
    print("=" * 65)

    print(f"\nTotal examples evaluated: {len(y_true)}")

    print("\nCATEGORY-WISE RESULTS")
    print("-" * 65)

    for i, category in enumerate(CATEGORIES):

        print(f"\n{category.upper()}")
        print(f"Precision : {precision[i]:.3f}")
        print(f"Recall    : {recall[i]:.3f}")
        print(f"F1 Score  : {f1[i]:.3f}")
        print(f"Support   : {support[i]}")

    print("\nOVERALL RESULTS")
    print("-" * 65)

    print(classification_report(
        y_true,
        y_pred,
        target_names=CATEGORIES,
        zero_division=0
    ))

    micro = precision_recall_fscore_support(
        y_true,
        y_pred,
        average="micro",
        zero_division=0
    )

    macro = precision_recall_fscore_support(
        y_true,
        y_pred,
        average="macro",
        zero_division=0
    )

    print(f"Micro F1: {micro[2]:.3f}")
    print(f"Macro F1: {macro[2]:.3f}")

    print("\nERROR ANALYSIS")
    print("=" * 65)

    if not errors:
        print("No misclassified examples!")
    else:
        for error in errors:
            print(f"\nExample: {error['id']}")
            print(f"Source: {error['source']}")
            print(f"Rewrite: {error['rewrite']}")
            print(f"False positives: {error['false_positives']}")
            print(f"False negatives: {error['false_negatives']}")


if __name__ == "__main__":
    evaluate()
