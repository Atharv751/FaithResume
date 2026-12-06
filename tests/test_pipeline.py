
import pytest

from src.pipeline import FaithResumePipeline


class FakeEvidenceMatcher:

    def __init__(self, matches):
        self.matches = matches

    def match_claims(self, claims, source_text):
        return self.matches


class FakeNLIVerifier:

    def __init__(self, label="entailment"):
        self.label = label

    def verify(self, premise, hypothesis):
        return {
            "label": self.label,
            "scores": {
                "contradiction": 0.01,
                "entailment": 0.98,
                "neutral": 0.01
            }
        }


def make_pipeline(matches, label="entailment"):
    return FaithResumePipeline(
        evidence_matcher=FakeEvidenceMatcher(matches),
        nli_verifier=FakeNLIVerifier(label)
    )


def test_pipeline_returns_claim_report():
    claim = "Developed a Python application"

    pipeline = make_pipeline({
        claim: [{
            "evidence": "Developed a Python application for data cleaning.",
            "similarity": 0.85,
            "above_threshold": True
        }]
    })

    report = pipeline.process(
        "Developed a Python application for data cleaning.",
        claim
    )

    assert report["total_claims"] == 1
    assert report["claims"][0]["claim"] == claim


def test_pipeline_marks_supported_claim():
    claim = "Developed a Python application"

    pipeline = make_pipeline({
        claim: [{
            "evidence": "Developed a Python application.",
            "similarity": 0.9,
            "above_threshold": True
        }]
    })

    report = pipeline.process(
        "Developed a Python application.",
        claim
    )

    assert report["claims"][0]["verdict"] == "supported"


def test_pipeline_marks_insufficient_evidence():
    claim = "Led a team of ten engineers"

    pipeline = make_pipeline(
        {
            claim: [{
                "evidence": "Collaborated with three developers.",
                "similarity": 0.4,
                "above_threshold": True
            }]
        },
        label="neutral"
    )

    report = pipeline.process(
        "Collaborated with three developers.",
        claim
    )

    assert (
        report["claims"][0]["verdict"]
        == "insufficient_evidence"
    )


def test_pipeline_marks_no_evidence():
    claim = "Reduced processing time by 40%."

    pipeline = make_pipeline({
        claim: [{
            "evidence": None,
            "similarity": None,
            "above_threshold": False
        }]
    })

    report = pipeline.process(
        "Worked with SQL databases.",
        claim
    )

    assert report["claims"][0]["verdict"] == "no_evidence"


def test_pipeline_marks_conflicting_evidence():
    claim = "Did not use Python"

    pipeline = make_pipeline(
        {
            claim: [{
                "evidence": "Used Python to build an application.",
                "similarity": 0.8,
                "above_threshold": True
            }]
        },
        label="contradiction"
    )

    report = pipeline.process(
        "Used Python to build an application.",
        claim
    )

    assert (
        report["claims"][0]["verdict"]
        == "conflicting_evidence"
    )


def test_pipeline_rejects_empty_source():
    pipeline = make_pipeline({})

    with pytest.raises(ValueError):
        pipeline.process(
            "",
            "Developed a Python application."
        )


def test_pipeline_rejects_empty_rewrite():
    pipeline = make_pipeline({})

    with pytest.raises(ValueError):
        pipeline.process(
            "Developed a Python application.",
            ""
        )
