# 🛡️ FaithResume

### Trust every claim in an AI-tailored resume.

**FaithResume is an AI-assisted, claim-level resume verification tool that helps reviewers identify unsupported claims and potential exaggerations introduced during AI-powered resume rewriting.**

Rather than assigning a single score to an entire resume, FaithResume examines individual claims, retrieves relevant evidence from the original resume, evaluates the relationship between each claim and its source evidence, and highlights potential forms of claim inflation.

**Built with Python, NLP, Sentence Transformers, DeBERTa-v3 and Streamlit.**

<p align="center">

[🚀 Live Demo](https://faithresume.streamlit.app/) · [💻 GitHub Repository](https://github.com/Atharv751/FaithResume.git)

</p>

---

## 📸 Product Preview

### 1. Resume Comparison

Compare the candidate's original resume with its AI-rewritten version. Upload PDF documents or paste resume text.

![FaithResume Dashboard](assets/screenshots/dashboard.png)

### 2. Analysis Overview

Get a high-level breakdown of total claims, supported claims, claims requiring review and potential inflation alerts.

![FaithResume Analysis Overview](assets/screenshots/analysis-overview.png)

### 3. Claim-Level Verification

Inspect individual rewritten claims, understand verification outcomes, review potential inflation signals and compare them against retrieved source evidence.

![FaithResume Claim Verification](assets/screenshots/claim-verification.png)

---

## 🎯 The Problem

AI-powered resume tailoring can unintentionally strengthen or alter candidate claims. Small wording changes can make a candidate's experience appear more substantial than what the original resume establishes.

Examples include:

| Inflation type | Example |
|---|---|
| Seniority inflation | "Contributed to" → "Led" |
| Scope inflation | A small project presented as enterprise-wide |
| Numerical inflation | 2,000 records → 20,000 records |
| Tool inflation | Adding technologies not mentioned in the source |
| Impact inflation | Introducing outcomes not established by the original resume |

These changes can be difficult to identify when reviewing an entire rewritten resume.

**FaithResume makes the verification process claim-specific and evidence-driven.**

## ⚙️ How It Works

The system follows a multi-stage verification pipeline:

1. **Resume Input:** Provide the original resume and its AI-rewritten version through text input or PDF uploads.
2. **Claim Extraction:** Extract achievement-oriented claims from the rewritten resume.
3. **Evidence Retrieval:** Use semantic similarity to retrieve potentially relevant passages from the original resume.
4. **NLI Assessment:** Use a Natural Language Inference model to assess whether retrieved evidence supports, contradicts or is neutral toward each claim.
5. **Inflation Detection:** Apply rule-based checks for seniority, scope, numerical, tool and impact inflation.
6. **Human Review:** Present claim-level findings, explanations, similarity scores and source evidence through an interactive dashboard.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Original Resume] --> C[Evidence Extraction]
    B[AI-Rewritten Resume] --> D[Claim Extraction]

    C --> E[Semantic Evidence Retrieval]
    D --> E

    E --> F[NLI Verification]

    D --> G[Rule-Based Inflation Detection]
    A --> G

    F --> H[Claim-Level Results]
    G --> H

    H --> I[Streamlit Dashboard]
    I --> J[Human Reviewer]
```

## ✨ Key Features

- **Claim-level verification:** Examine rewritten resume statements individually.
- **Semantic evidence retrieval:** Find potentially relevant source passages using sentence embeddings.
- **NLI-based assessment:** Evaluate the relationship between claims and retrieved evidence.
- **Inflation detection:** Identify potential changes in seniority, scope, numbers, tools and impact.
- **Evidence-backed explanations:** Display source passages and explanations to help reviewers understand flagged claims.
- **PDF and text input:** Analyse resumes through uploaded PDF documents or pasted text.
- **Interactive dashboard:** Review analysis results through a dark-themed Streamlit interface.
- **Human-in-the-loop workflow:** Keep final decisions with the reviewer rather than automating candidate rejection.

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core application and processing logic |
| Streamlit | Interactive web dashboard |
| spaCy | Text processing and claim extraction |
| Sentence Transformers | Semantic evidence retrieval |
| DeBERTa-v3 NLI Cross-Encoder | Claim-evidence assessment |
| PyTorch | Deep learning model execution |
| Pytest | Automated testing |

## 📂 Project Structure

```text
FaithResume/
│
├── app/
│   └── dashboard.py
│
├── assets/
│   └── screenshots/
│       ├── dashboard.png
│       ├── analysis_overview.png
│       └── claim_verification.png
│
├── data/
│   ├── pairs.jsonl
│   └── evidence_pairs.jsonl
│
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
│
├── tests/
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 🚀 Getting Started

Follow these steps to run FaithResume locally.

### Prerequisites

- Python 3.11
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Atharv751/FaithResume.git
cd FaithResume
```

### 2. Create a virtual environment

```bash
python3.11 -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If the spaCy English model is not already installed, run:

```bash
python -m spacy download en_core_web_sm
```

### 4. Launch the application

```bash
streamlit run app/dashboard.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## 🧪 Testing

Run the automated test suite:

```bash
python -m pytest -q
```

**Current development test status: 68 passing tests.**

## 📊 Evaluation

FaithResume includes separate evaluation scripts for its core components.

| Evaluation script | Purpose |
|---|---|
| `src/evaluate.py` | Rule-based inflation detection |
| `src/evaluate_evidence.py` | NLI-based evidence assessment |
| `src/evaluate_relevance.py` | Semantic evidence retrieval |

The accompanying JSONL datasets contain labelled examples used during development.

### Evaluation limitations

The current evaluation datasets are small and include synthetic examples. Their results should not be interpreted as evidence of production-level accuracy or generalisation to arbitrary resumes.

Further evaluation using diverse, independently annotated and representative resume data is necessary before considering production use.

## ⚠️ Limitations

FaithResume is an experimental prototype. Its outputs should be treated as signals for human review.

- Semantic similarity does not establish that a passage actually supports a claim.
- NLI predictions can misclassify neutral or unrelated passages.
- Rule-based inflation checks may flag legitimate changes or miss complex paraphrases.
- Numerical comparisons are not yet fully claim-aligned.
- Missing retrieved evidence does not prove that a claim is false.
- Resume formatting and PDF extraction can affect claim and evidence extraction.
- Scanned, image-only PDFs require OCR, which is not currently supported.

A reviewer must inspect the original source before making a decision.

## 🔒 Responsible Use

FaithResume is designed to improve transparency and verification in AI-assisted resume editing.

It should not be used to automatically reject candidates, infer dishonesty or make hiring decisions.

A flagged claim is an invitation to inspect the available evidence, not proof of misconduct.

**Final decisions must always remain with a human reviewer.**

## 🛣️ Future Improvements

- More robust claim-to-evidence alignment.
- Improved handling of numerical and contextual contradictions.
- Better uncertainty calibration.
- Evaluation on independently annotated and diverse resume datasets.
- Reviewer feedback and correction workflows.
- More comprehensive handling of PDF formatting and document structures.

## 👨‍💻 Author

**Atharv Kumar**

Independent project exploring trustworthy AI, Natural Language Processing and claim-level verification in AI-assisted resume rewriting.

[GitHub](https://github.com/Atharv751) · [Project Repository](https://github.com/Atharv751/FaithResume)