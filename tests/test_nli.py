
import numpy as np
import pytest

from src.nli import NLIVerifier


class FakeCrossEncoder:
    """Mock model for testing NLI predictions."""

    def __init__(self, scores):
        self.scores = scores

    def predict(self, pairs):
        return np.array([self.scores])


def test_entailment_prediction():
    model = FakeCrossEncoder([0.1, 5.0, 0.2])
    verifier = NLIVerifier(model=model)

    result = verifier.verify(
        "Developed a Python application for data cleaning.",
        "Developed a Python application."
    )

    assert result["label"] == "entailment"


def test_contradiction_prediction():
    model = FakeCrossEncoder([5.0, 0.1, 0.2])
    verifier = NLIVerifier(model=model)

    result = verifier.verify(
        "Collaborated with three developers.",
        "Did not collaborate with anyone."
    )

    assert result["label"] == "contradiction"


def test_neutral_prediction():
    model = FakeCrossEncoder([0.1, 0.2, 5.0])
    verifier = NLIVerifier(model=model)

    result = verifier.verify(
        "Worked with SQL databases.",
        "Reduced processing time by 40%."
    )

    assert result["label"] == "neutral"


def test_empty_premise():
    verifier = NLIVerifier(
        model=FakeCrossEncoder([0.1, 5.0, 0.2])
    )

    with pytest.raises(ValueError):
        verifier.verify(
            "",
            "Developed a Python application."
        )


def test_empty_hypothesis():
    verifier = NLIVerifier(
        model=FakeCrossEncoder([0.1, 5.0, 0.2])
    )

    with pytest.raises(ValueError):
        verifier.verify(
            "Developed a Python application.",
            ""
        )


def test_scores_sum_to_one():
    verifier = NLIVerifier(
        model=FakeCrossEncoder([1.0, 2.0, 3.0])
    )

    result = verifier.verify(
        "Worked with SQL databases.",
        "Used SQL databases."
    )

    total = sum(result["scores"].values())

    assert abs(total - 1.0) < 0.0001

def test_premise_and_hypothesis_order():
    class RecordingCrossEncoder:
        def __init__(self):
            self.received_pairs = None

        def predict(self, pairs):
            self.received_pairs = pairs
            return np.array([[0.1, 5.0, 0.2]])

    model = RecordingCrossEncoder()
    verifier = NLIVerifier(model=model)

    evidence = "Developed a Python application."
    claim = "Developed an application."

    verifier.verify(evidence, claim)

    assert model.received_pairs == [(evidence, claim)]