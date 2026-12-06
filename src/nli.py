
import numpy as np
from sentence_transformers import CrossEncoder


class NLIVerifier:
    """
    Checks whether an original resume sentence supports
    a rewritten resume claim using Natural Language Inference.
    """

    LABELS = [
        "contradiction",
        "entailment",
        "neutral"
    ]

    def __init__(
        self,
        model_name="cross-encoder/nli-deberta-v3-small",
        model=None
    ):
        # Allow model injection for testing.
        self.model = model or CrossEncoder(model_name)

    def verify(self, premise, hypothesis):
        """
        Compare source evidence (premise) with a rewritten
        resume claim (hypothesis).
        """

        if not premise or not premise.strip():
            raise ValueError("Premise cannot be empty.")

        if not hypothesis or not hypothesis.strip():
            raise ValueError("Hypothesis cannot be empty.")

        # The order matters: evidence first, claim second.
        logits = self.model.predict([
            (premise, hypothesis)
        ])

        logits = np.asarray(logits).reshape(-1)

        if len(logits) != len(self.LABELS):
            raise ValueError(
                "Expected three NLI scores: contradiction, "
                "entailment, and neutral."
            )

        # Convert raw model scores into probabilities.
        exp_scores = np.exp(logits - np.max(logits))
        probabilities = exp_scores / exp_scores.sum()

        predicted_index = int(np.argmax(probabilities))
        predicted_label = self.LABELS[predicted_index]

        return {
            "premise": premise,
            "hypothesis": hypothesis,
            "label": predicted_label,
            "scores": {
                label: round(float(probability), 4)
                for label, probability in zip(
                    self.LABELS,
                    probabilities
                )
            }
        }


if __name__ == "__main__":

    verifier = NLIVerifier()

    examples = [
        (
            "Developed a Python application for automating data cleaning.",
            "Developed a Python application."
        ),
        (
            "Collaborated with three developers on the project.",
            "Led a team of ten engineers."
        ),
        (
            "Worked with SQL databases to organize customer information.",
            "Reduced processing time by 40%."
        )
    ]

    print("\nNLI VERIFICATION RESULTS")
    print("=" * 60)

    for premise, hypothesis in examples:

        result = verifier.verify(premise, hypothesis)

        print(f"\nEvidence: {result['premise']}")
        print(f"Claim: {result['hypothesis']}")
        print(f"Prediction: {result['label']}")

        print("Confidence scores:")
        for label, score in result["scores"].items():
            print(f"  {label}: {score}")

        print("-" * 60)
