# FaithResume

**A claim-level faithfulness checker for AI-tailored resumes.**

FaithResume is a prototype designed to help reviewers inspect whether claims introduced or strengthened during AI-assisted resume rewriting are supported by the candidate's original resume.

Rather than assigning a single score to an entire resume, FaithResume extracts individual claims, retrieves potentially relevant source evidence, evaluates the relationship between the evidence and each claim, and flags possible forms of claim inflation.

The system is intended as a **human-in-the-loop review aid**, not an automated hiring or candidate-rejection system.

## The problem

AI-assisted resume tailoring can unintentionally introduce changes that are difficult to notice during review, including:

- **Seniority inflation:** changing "contributed to" into "led".
- **Scope inflation:** presenting a small project as enterprise-scale.
- **Numerical inflation:** changing reported quantities or performance metrics.
- **Tool inflation:** adding technologies not mentioned in the original resume.
- **Impact inflation:** introducing outcomes or business impact not established by the source.

FaithResume aims to make these changes easier to inspect at the individual-claim level.

## How it works

1. **Input:** Provide an original resume and an AI-rewritten resume. PDF resume uploads are supported.
2. **Claim extraction:** Extract achievement-oriented statements from the rewritten resume.
3. **Evidence retrieval:** Retrieve potentially relevant passages from the original resume using semantic similarity.
4. **Evidence assessment:** Use a Natural Language Inference (NLI) model to assess whether retrieved evidence supports, contradicts, or is neutral toward each claim.
5. **Inflation detection:** Apply rule-based checks for seniority, scope, numerical, tool, and impact changes.
6. **Human review:** Present claim-level findings, explanations, similarity scores, and retrieved evidence in a Streamlit dashboard.

## Architecture

```mermaid
flowchart TD
    A[Original Resume] --> C[Evidence Extraction]
    B[Rewritten Resume] --> D[Claim Extraction]
    C --> E[Semantic Evidence Retrieval]
    D --> E
    E --> F[NLI Verification]
    D --> G[Inflation Detection]
    A --> G
    F --> H[Claim-level Results]
    G --> H
    H --> I[Streamlit Review Dashboard]
    I --> J[Human Reviewer]
```

## Technology stack

- **Python 3.11** — application and processing logic
- **Streamlit** — interactive review dashboard
- **spaCy** — text processing and claim extraction
- **Sentence Transformers** — semantic evidence retrieval
- **DeBERTa-v3 NLI cross-encoder** — evidence and claim assessment
- **Pytest** — automated testing

## Project structure

```text
faithresume/
├── app/
│   └── dashboard.py
├── data/
│   ├── pairs.jsonl
│   └── evidence_pairs.jsonl
├── src/
│   ├── claims.py
│   ├── evidence.py
│   ├── explanations.py
│   ├── nli.py
│   ├── pdf_parser.py
│   ├── pipeline.py
│   ├── rules.py
│   ├── evaluate.py
│   ├── evaluate_evidence.py
│   └── evaluate_relevance.py
├── tests/
├── requirements.txt
└── README.md
```

## Getting started

### Prerequisites

- Python 3.11
- pip
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/Atharv751/FaithResume.git
cd FaithResume
```

Create and activate a virtual environment:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Download the spaCy English model if it is not already installed:

```bash
python -m spacy download en_core_web_sm
```

### Run the dashboard

```bash
streamlit run app/dashboard.py
```

Open the local URL displayed in the terminal.

## Testing

Run the automated test suite:

```bash
python -m pytest -q
```

The current development test suite contains **68 passing tests**.

## Evaluation

The repository includes separate evaluation scripts:

- `src/evaluate.py` — evaluates rule-based inflation detection.
- `src/evaluate_evidence.py` — evaluates NLI-based evidence assessment.
- `src/evaluate_relevance.py` — evaluates semantic evidence retrieval.

The accompanying JSONL datasets contain labelled examples used during development.

**Evaluation caveat:** The current datasets are small and include synthetic examples. Their results should not be interpreted as evidence of production-level accuracy or generalization to arbitrary resumes. Independent evaluation on diverse, representative resume data is still required.

## Limitations

FaithResume is an experimental prototype. Its findings should be interpreted as signals for human review.

- Semantic similarity does not prove that a passage supports a claim.
- NLI predictions can misclassify neutral or unrelated passages.
- Rule-based inflation checks can flag legitimate changes or miss more complex paraphrases.
- Numerical comparisons are not yet fully claim-aligned.
- Missing evidence does not prove that a claim is false.
- Resume formatting and PDF extraction can affect claim and evidence extraction.

A reviewer must inspect the original source and make the final decision.

## Responsible use

FaithResume is designed to support transparency and verification in AI-assisted resume editing.

It should not be used to automatically reject candidates, infer dishonesty, or make hiring decisions. A flagged claim is an invitation to inspect the available evidence, not proof of misconduct.

## Future improvements

- More robust claim-to-evidence alignment.
- Better handling of numerical and contextual contradictions.
- Improved uncertainty calibration.
- Evaluation on independently annotated, diverse resume datasets.
- Reviewer feedback and correction workflows.

## Author

Developed as an independent project exploring trustworthy AI, NLP, and claim-level verification in AI-assisted resume rewriting.
