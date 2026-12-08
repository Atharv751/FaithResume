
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


def test_pipeline_detects_mixed_entailment_and_contradiction():
    claim = "Used Python to develop an application"

    class MixedNLIVerifier:
        def __init__(self):
            self.calls = 0

        def verify(self, premise, hypothesis):
            self.calls += 1

            label = (
                "entailment"
                if self.calls == 1
                else "contradiction"
            )

            return {
                "label": label,
                "scores": {
                    "contradiction": 0.98 if label == "contradiction" else 0.01,
                    "entailment": 0.98 if label == "entailment" else 0.01,
                    "neutral": 0.01
                }
            }

    pipeline = FaithResumePipeline(
        evidence_matcher=FakeEvidenceMatcher({
            claim: [
                {
                    "evidence": "Used Python to develop an application.",
                    "similarity": 0.9
                },
                {
                    "evidence": "Did not use Python in the project.",
                    "similarity": 0.8
                }
            ]
        }),
        nli_verifier=MixedNLIVerifier()
    )

    report = pipeline.process(
        "Used Python to develop an application. "
        "Did not use Python in the project.",
        claim
    )

    assert report["claims"][0]["verdict"] == "conflicting_evidence"


def test_pipeline_preserves_all_verified_evidence():
    claim = "Developed a Python application"

    pipeline = make_pipeline({
        claim: [
            {
                "evidence": "Developed a Python application.",
                "similarity": 0.9
            },
            {
                "evidence": "Used Python for data processing.",
                "similarity": 0.8
            }
        ]
    })

    report = pipeline.process(
        "Developed a Python application. Used Python for data processing.",
        claim
    )

    item = report["claims"][0]

    assert len(item["evidence"]) == 2
    assert item["best_evidence"]["similarity"] == 0.9
    assert item["verdict"] == "supported"


def test_inflation_uses_claim_specific_evidence(monkeypatch):
    from src import pipeline as pipeline_module

    claim = "Developed a Python and React application"

    captured = {}

    def fake_detect_inflation(source, rewrite):
        captured["source"] = source
        captured["rewrite"] = rewrite

        return {
            "seniority": False,
            "scope": [],
            "number": [],
            "tool": [],
            "impact": []
        }

    monkeypatch.setattr(
        pipeline_module,
        "detect_inflation",
        fake_detect_inflation
    )

    relevant_evidence = "Developed an application using Python."

    pipeline = make_pipeline({
        claim: [{
            "evidence": relevant_evidence,
            "similarity": 0.9
        }]
    })

    pipeline.process(
        "Developed an application using Python. "
        "Used React in a completely different project.",
        claim
    )

    assert captured["source"] == relevant_evidence
    assert captured["rewrite"] == claim



def test_pipeline_selects_entailing_evidence_over_higher_ranked_neutral():
    claim = "Developed and deployed a web application"

    short_evidence = "Developed a web application"

    complete_evidence = (
        "Developed and deployed a web application "
        "for internal project use."
)

    class SelectiveNLIVerifier:
        def verify(self, premise, hypothesis):
            if premise == short_evidence:
                return {
                    "label": "neutral",
                    "scores": {
                        "contradiction": 0.001,
                        "entailment": 0.001,
                        "neutral": 0.998
                    }
                }

            return {
                "label": "entailment",
                "scores": {
                    "contradiction": 0.001,
                    "entailment": 0.98,
                    "neutral": 0.019
                }
            }

    pipeline = FaithResumePipeline(
        evidence_matcher=FakeEvidenceMatcher({
            claim: [
                {
                    "evidence": short_evidence,
                    "similarity": 0.64
                },
                {
                    "evidence": complete_evidence,
                    "similarity": 0.49
                }
            ]
        }),
        nli_verifier=SelectiveNLIVerifier()
    )

    report = pipeline.process(
        short_evidence + ". " + complete_evidence,
        claim
    )

    item = report["claims"][0]

    assert item["top_ranked_evidence"]["evidence"] == short_evidence
    assert item["best_evidence"]["evidence"] == complete_evidence
    assert item["best_evidence"]["nli_label"] == "entailment"
    assert item["verdict"] == "supported"


def test_unrelated_contradiction_does_not_create_conflict():
    claim = "Developed a machine learning model using Python"

    pipeline = make_pipeline(
        {
            claim: [{
                "evidence": (
                    "Organized a university cultural festival "
                    "and coordinated volunteers."
                ),
                "similarity": 0.35
            }]
        },
        label="contradiction"
    )

    report = pipeline.process(
        "Organized a university cultural festival "
        "and coordinated volunteers.",
        claim
    )

    assert report["claims"][0]["verdict"] == "insufficient_evidence"


def test_explicit_negation_still_creates_conflict():
    claim = "Did not use Python to develop an application"

    pipeline = make_pipeline(
        {
            claim: [{
                "evidence": "Used Python to develop an application.",
                "similarity": 0.85
            }]
        },
        label="contradiction"
    )

    report = pipeline.process(
        "Used Python to develop an application.",
        claim
    )

    assert report["claims"][0]["verdict"] == "conflicting_evidence"
