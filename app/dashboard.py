import sys
from pathlib import Path

# Add the project root to Python's module search path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from src.pipeline import FaithResumePipeline
from src.pdf_parser import extract_text_from_pdf

# ---------- PAGE CONFIGURATION ----------

st.set_page_config(
    page_title="FaithResume | Resume Integrity",
    page_icon="🛡️",
    layout="wide"
)


# ---------- LOAD AI PIPELINE ONCE ----------

@st.cache_resource
def load_pipeline():
    return FaithResumePipeline()


# ---------- CUSTOM STYLING ----------

st.markdown("""
<style>
    .stApp { background: #0B1020; color: #E8EEF9; }
    .block-container { max-width: 1320px; padding-top: 2.4rem; padding-bottom: 3.5rem; }
    section[data-testid="stSidebar"] { background: #0E1728; border-right: 1px solid #25314A; }
    section[data-testid="stSidebar"] .block-container { padding: 2rem 1.15rem 1.5rem; }
    .sidebar-brand { color: #F1F5FF; font-size: 1.45rem; font-weight: 800; letter-spacing: -0.8px; margin-bottom: 4px; }
    .sidebar-caption { color: #8290AA; font-size: 0.68rem; letter-spacing: 1.6px; font-weight: 700; }
    .sidebar-section { color: #8290AA; font-size: 0.68rem; font-weight: 750; letter-spacing: 1.4px; margin-top: 30px; margin-bottom: 12px; }
    .sidebar-item { padding: 11px 12px; border-radius: 9px; color: #C5D0E2; font-size: 0.9rem; margin-bottom: 6px; }
    .sidebar-active { background: #202D46; color: #9CB0FF; font-weight: 650; border-left: 3px solid #6D8CFF; }
    .sidebar-footer { color: #8290AA; font-size: 0.76rem; line-height: 1.7; }
    .hero-shell { background: linear-gradient(120deg, #17243B 0%, #111B2E 58%, #17213A 100%); border: 1px solid #2A3A59; border-radius: 20px; padding: 30px 32px; margin: 0.25rem 0 1.8rem; }
    .hero-eyebrow { color: #9CB0FF; font-size: 0.70rem; font-weight: 750; letter-spacing: 1.8px; text-transform: uppercase; margin-bottom: 12px; }
    .hero-title { color: #F1F5FF; font-size: clamp(2rem, 4vw, 2.8rem); font-weight: 800; letter-spacing: -1.7px; line-height: 1.12; margin: 0 0 12px; }
    .hero-copy { color: #AAB8CF; font-size: 1rem; line-height: 1.65; max-width: 760px; margin: 0; }
    .hero-pill { display: inline-block; border: 1px solid #3A4D73; background: rgba(109, 140, 255, 0.10); color: #B7C5FF; border-radius: 999px; padding: 6px 11px; font-size: 0.72rem; font-weight: 650; letter-spacing: 0.4px; margin-top: 20px; }
    h1, h2, h3 { color: #E8EEF9; letter-spacing: -0.5px; }
    div[data-testid="stTextArea"] textarea { background: #121C2E; color: #E8EEF9; border: 1px solid #34435E; border-radius: 12px; line-height: 1.55; }
    div[data-testid="stTextArea"] textarea:focus { border-color: #6D8CFF; box-shadow: 0 0 0 1px #6D8CFF; }
    div[data-testid="stFileUploader"] section { background: #121C2E; border: 1px dashed #465879; border-radius: 12px; }
    div[data-testid="stFileUploader"] section:hover { border-color: #6D8CFF; }
    div[data-testid="stButton"] > button[kind="primary"] { background: linear-gradient(90deg, #5578F5, #7895FF); color: #FFFFFF; border: 0; border-radius: 10px; min-height: 3rem; font-weight: 700; }
    div[data-testid="stButton"] > button[kind="primary"]:hover { border: 1px solid #A9BAFF; box-shadow: 0 5px 22px rgba(83, 119, 245, 0.25); }
    div[data-testid="stMetric"] { background: #121C2E; padding: 18px 20px; border-radius: 13px; border: 1px solid #293852; }
    div[data-testid="stMetric"] label { color: #9EACC3; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #F1F5FF; }
    div[data-testid="stExpander"] { border: 1px solid #2B3A54; border-radius: 10px; background: #101A2B; }
    div[data-testid="stAlert"] { border-radius: 10px; }
    hr { border-color: #293852; }
    .input-label { color: #E8EEF9; font-size: 0.95rem; font-weight: 700; margin: 0 0 8px; }
    .input-hint { color: #8796AF; font-size: 0.78rem; margin: 0 0 10px; }
    div[data-testid="stRadio"] label { color: #D5DEEF; }
    @media (max-width: 700px) { .block-container { padding: 1.2rem 1rem 2rem; } .hero-shell { padding: 23px 20px; } }
    /* Results workspace */

.results-heading {
    font-size: 1.65rem;
    font-weight: 800;
    color: #F1F5FF;
    letter-spacing: -0.7px;
    margin-bottom: 5px;
}

.results-description {
    color: #8F9DB5;
    font-size: 0.88rem;
    margin-bottom: 22px;
}

.claim-card-label {
    color: #8FA5D8;
    font-size: 0.70rem;
    font-weight: 750;
    letter-spacing: 1.3px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.claim-card-title {
    color: #F1F5FF;
    font-size: 1.05rem;
    font-weight: 700;
    line-height: 1.5;
    margin-bottom: 12px;
}

.evidence-label {
    color: #9CB0FF;
    font-size: 0.75rem;
    font-weight: 750;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.review-note {
    background: #17243B;
    border: 1px solid #344767;
    border-radius: 10px;
    padding: 13px 16px;
    color: #B8C6DC;
    font-size: 0.83rem;
    line-height: 1.6;
}
</style>
""", unsafe_allow_html=True)


# ---------- SIDEBAR ----------

with st.sidebar:

    st.markdown("""
        <div class="sidebar-brand">
            🛡️ FaithResume
        </div>
        <div class="sidebar-caption">
            RESUME INTELLIGENCE
        </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">WORKSPACE</div>',
                unsafe_allow_html=True)

    st.markdown("""
        <div class="sidebar-item sidebar-active">
            ◈ &nbsp; Overview
        </div>
        <div class="sidebar-item">
            ▤ &nbsp; Resume Analysis
        </div>
        <div class="sidebar-item">
            ◉ &nbsp; Evaluation
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown('<div class="sidebar-section">ABOUT</div>',
                unsafe_allow_html=True)

    st.markdown("""
        <div class="sidebar-footer">
            AI-assisted resume verification.<br><br>
            Detect unsupported claims, inflated
            achievements and changes in seniority.
            <br><br>
            <b>Human-reviewed decisions</b><br>
            Version 1.0 · Beta
        </div>
    """, unsafe_allow_html=True)
# ---------- PRODUCT HEADER ----------

st.markdown("""
    <div class="hero-shell">
        <div class="hero-eyebrow">Resume intelligence · Beta</div>
        <div class="hero-title">Trust every claim.</div>
        <p class="hero-copy">
            Compare an AI-rewritten resume with its original source.
            Surface unsupported claims, changes in seniority and
            potentially inflated achievements — with evidence for
            a human reviewer.
        </p>
        <div class="hero-pill">AI-assisted analysis &nbsp;·&nbsp; Human-reviewed decisions</div>
    </div>
""", unsafe_allow_html=True)


# ---------- RESUME INPUTS ----------

st.subheader("Compare resume versions")
st.caption(
    "Provide the original resume and the AI-tailored version. "
    "FaithResume will examine rewritten claims against the source evidence."
)

input_mode = st.radio(
    "Choose how you want to provide resumes:",
    ["Paste text", "Upload PDFs"],
    horizontal=True
)

original_resume = ""
rewritten_resume = ""
original_pdf = None
rewritten_pdf = None

if input_mode == "Paste text":

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="input-label">01 · Original resume</div>'
                    '<div class="input-hint">The candidate’s source document</div>',
                    unsafe_allow_html=True)

        original_resume = st.text_area(
            "Original resume content",
            height=300,
            placeholder="Paste the candidate's original resume here...",
            label_visibility="collapsed"
        )

    with col2:
        st.markdown('<div class="input-label">02 · AI-rewritten resume</div>'
                    '<div class="input-hint">The tailored version to verify</div>',
                    unsafe_allow_html=True)

        rewritten_resume = st.text_area(
            "Rewritten resume content",
            height=300,
            placeholder="Paste the AI-tailored resume here...",
            label_visibility="collapsed"
        )

else:

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="input-label">01 · Original resume PDF</div>',
                    unsafe_allow_html=True)

        original_pdf = st.file_uploader(
            "Upload original resume",
            type=["pdf"],
            key="original_pdf"
        )

    with col2:
        st.markdown('<div class="input-label">02 · AI-rewritten resume PDF</div>',
                    unsafe_allow_html=True)

        rewritten_pdf = st.file_uploader(
            "Upload rewritten resume",
            type=["pdf"],
            key="rewritten_pdf"
        )

    st.caption(
        "Upload text-based PDFs. Scanned PDFs containing only images "
        "are not supported yet and will require OCR."
    )


# ---------- ANALYZE BUTTON ----------

analyze = st.button(
    "Analyze resume →",
    type="primary",
    use_container_width=True
)


if analyze:

    st.session_state.pop("analysis_report", None)

    if input_mode == "Paste text":

        if not original_resume.strip() or not rewritten_resume.strip():
            st.error("Please provide both resume versions.")

            st.stop()

    else:

        if original_pdf is None or rewritten_pdf is None:
            st.error("Please upload both resume PDFs.")

            st.stop()

    try:

        with st.spinner(
            "Extracting resume text and analyzing claims..."
        ):

            # Extract text when the user uploads PDFs.
            if input_mode == "Upload PDFs":

                original_resume = extract_text_from_pdf(original_pdf)

                rewritten_resume = extract_text_from_pdf(rewritten_pdf)

            pipeline = load_pipeline()

            report = pipeline.process(
                original_resume,
                rewritten_resume
            )

            st.session_state["analysis_report"] = report

    except ValueError as error:

        st.error(str(error))

    except Exception as error:

        st.error("Something went wrong during resume analysis.")

        with st.expander("Technical error details"):
            st.exception(error)


# ---------- DISPLAY ANALYSIS ----------

if "analysis_report" in st.session_state:

    report = st.session_state["analysis_report"]
    claims = report.get("claims", [])

    st.divider()

    # ---------- OVERVIEW HEADER ----------

    st.markdown(
        '<div class="results-heading">Analysis overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="results-description">'
        'A claim-level breakdown of the AI-rewritten resume, '
        'its source evidence and potential inflation signals.'
        '</div>',
        unsafe_allow_html=True
    )

    total_claims = len(claims)

    supported_count = sum(
        item["verdict"] == "supported"
        and not item["inflation_detected"]
        for item in claims
    )

    flagged_count = sum(
        item["inflation_detected"]
        for item in claims
    )

    review_count = sum(
        item["verdict"] != "supported"
        or item["inflation_detected"]
        for item in claims
    )

    # ---------- SUMMARY METRICS ----------

    metric1, metric2, metric3, metric4 = st.columns(4)

    with metric1:
        st.metric("Total claims", total_claims)

    with metric2:
        st.metric("Supported claims", supported_count)

    with metric3:
        st.metric("Requiring review", review_count)

    with metric4:
        st.metric("Inflation alerts", flagged_count)

    st.markdown(
        '<div class="review-note">'
        '<b>Important:</b> A claim requiring review is not necessarily '
        'false. It means the available source evidence does not establish '
        'it, or an inflation check has identified a potential issue.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # ---------- CLAIM REVIEW WORKSPACE ----------

    st.markdown(
        '<div class="results-heading">Claim-by-claim review</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="results-description">'
        'Inspect each rewritten claim, its verification status, '
        'inflation signals and matching original-resume evidence.'
        '</div>',
        unsafe_allow_html=True
    )

    verdict_labels = {
        "supported": "Supported",
        "insufficient_evidence": "Insufficient evidence",
        "no_evidence": "No supporting evidence",
        "conflicting_evidence": "Potential evidence conflict"
    }

    if not claims:
        st.info("No claims were extracted from the rewritten resume.")

    for index, item in enumerate(claims, start=1):

        claim = item["claim"]
        verdict = item["verdict"]
        evidence_items = item["evidence"]
        inflation_flags = item["inflation_flags"]

        label = verdict_labels.get(
            verdict,
            verdict.replace("_", " ").title()
        )

        with st.container(border=True):

            # ---------- CLAIM HEADER ----------

            st.markdown(
                f'<div class="claim-card-label">CLAIM {index:02d}</div>',
                unsafe_allow_html=True
            )

            st.markdown(f"**{claim}**")

            # ---------- VERDICT ----------

            if verdict == "supported" and not item["inflation_detected"]:

                st.success(f"✓ {label}")

            elif verdict == "supported":

                st.warning(
                    f"⚠ {label} — inflation check requires review"
                )

            else:

                st.warning(f"⚠ {label}")

            # ---------- EXPLANATION ----------

            st.markdown("**Why this result?**")
            st.write(item["explanation"])

            # ---------- INFLATION SIGNALS ----------

            if inflation_flags:

                st.markdown("**Potential inflation signals**")

                for category, values in inflation_flags.items():

                    category_name = category.replace(
                        "_", " "
                    ).title()

                    if isinstance(values, list):

                        if values:
                            st.warning(
                                f"{category_name}: {', '.join(values)}"
                            )

                    elif values:

                        st.warning(category_name)

            else:

                st.caption(
                    "✓ No inflation detected by current rule-based checks."
                )

            st.divider()

            # ---------- BEST MATCHING EVIDENCE ----------

            st.markdown(
                '<div class="evidence-label">'
                'BEST MATCHING SOURCE EVIDENCE'
                '</div>',
                unsafe_allow_html=True
            )

            best_evidence = item.get("best_evidence")

            if best_evidence:

                st.info(
                    f"Original resume: {best_evidence['evidence']}"
                )

                similarity = best_evidence.get("similarity")

                if similarity is not None:

                    st.caption(
                        f"Similarity score: {similarity:.3f} "
                        "· NLI assessment: "
                        f"{best_evidence['nli_label'].title()}"
                    )

            else:

                st.info(
                    "No sufficiently relevant source evidence "
                    "was retrieved for this claim."
                )

            # ---------- ALL RETRIEVED EVIDENCE ----------

            if evidence_items:

                with st.expander(
                    f"Explore all retrieved evidence ({len(evidence_items)})"
                ):

                    for evidence_index, evidence in enumerate(
                        evidence_items,
                        start=1
                    ):

                        similarity = evidence.get("similarity")

                        similarity_text = (
                            f"{similarity:.3f}"
                            if similarity is not None
                            else "N/A"
                        )

                        st.markdown(
                            f"**Evidence {evidence_index}** "
                            f"· Similarity: `{similarity_text}`"
                        )

                        st.write(evidence["evidence"])

                        st.write(
                            f"**NLI result:** "
                            f"{evidence['nli_label'].title()}"
                        )

                        with st.expander("View NLI confidence scores"):

                            st.json(evidence["nli_scores"])

                        if evidence_index < len(evidence_items):
                            st.divider()

    # ---------- FINAL DISCLAIMER ----------

    st.divider()

    st.caption(
        "FaithResume is an evidence-review assistant. "
        "Its automated findings should be reviewed by a human "
        "before making hiring or candidate decisions."
    )

else:
    st.caption(
        "Your analysis will show claim-level evidence, "
        "inflation alerts and explanations."
    )
