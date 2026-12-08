
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
)
from sentence_transformers import SentenceTransformer


DATA_PATH = Path("data/evidence_pairs.jsonl")
MODEL_NAME = "all-MiniLM-L6-v2"


def evaluate():
    print("\nLoading relevance model...")
    model = SentenceTransformer(MODEL_NAME)

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    if not records:
        raise ValueError("Evidence dataset is empty.")

    for item in records:
        label = item.get("expected_relevance")

        if label not in {"relevant", "unrelated"}:
            raise ValueError(
                f"Invalid relevance label in {item.get('id')}: {label}"
            )

    evidence_texts = [item["evidence"] for item in records]
    claim_texts = [item["claim"] for item in records]

    # Encode all evidence and claims in batches.
    evidence_embeddings = model.encode(
        evidence_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    claim_embeddings = model.encode(
        claim_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    # Cosine similarity because embeddings are normalized.
    similarities = np.sum(
        evidence_embeddings * claim_embeddings,
        axis=1,
    )

    y_true = np.array([
        1 if item["expected_relevance"] == "relevant" else 0
        for item in records
    ])

    results = {
        "relevant": [],
        "unrelated": [],
    }

    print("\n" + "=" * 70)
    print("       FAITHRESUME - SEMANTIC RELEVANCE EVALUATION")
    print("=" * 70)

    for item, similarity in zip(records, similarities):
        relevance = item["expected_relevance"]
        results[relevance].append(float(similarity))

        print(
            f"\n{item['id']} | "
            f"Relevance: {relevance} | "
            f"Similarity: {similarity:.4f}"
        )

        print(f"Evidence: {item['evidence']}")
        print(f"Claim: {item['claim']}")

    print("\n" + "=" * 70)
    print("SIMILARITY SUMMARY")
    print("=" * 70)

    for category, scores in results.items():
        if scores:
            print(f"\n{category.upper()}")
            print(f"Count: {len(scores)}")
            print(f"Mean: {np.mean(scores):.4f}")
            print(f"Minimum: {np.min(scores):.4f}")
            print(f"Maximum: {np.max(scores):.4f}")

    print("\n" + "=" * 70)
    print("THRESHOLD-FREE RANKING METRICS")
    print("=" * 70)

    if len(np.unique(y_true)) == 2:
        roc_auc = roc_auc_score(y_true, similarities)
        avg_precision = average_precision_score(
            y_true,
            similarities,
        )

        print(f"\nROC-AUC: {roc_auc:.4f}")
        print(f"Average Precision: {avg_precision:.4f}")

    else:
        print("Both relevance classes are required for these metrics.")

    print("\n" + "=" * 70)
    print(f"Total records evaluated: {len(records)}")
    print("=" * 70)


if __name__ == "__main__":
    evaluate()
