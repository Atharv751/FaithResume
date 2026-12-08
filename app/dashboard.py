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
    page_icon="🔍",
    layout="wide"
)


# ---------- LOAD AI PIPELINE ONCE ----------

@st.cache_resource
def load_pipeline():
    return FaithResumePipeline()


# ---------- CUSTOM STYLING ----------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    .main-title {
        font-size: 2.5rem;
        font-weight: 750;
        letter-spacing: -1.5px;
    }

    .subtitle {
        color: #9299A5;
        font-size: 1rem;
        margin-bottom: 2rem;
    }

    div[data-testid="stMetric"] {
        background: rgba(128,128,128,0.07);
        padding: 18px;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.15);
    }
</style>
""", unsafe_allow_html=True)


# ---------- HEADER ----------

st.markdown(
    '<div class="main-title">FaithResume 🔍</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI-powered resume claim verification and faithfulness analysis.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()



# ---------- RESUME INPUTS ----------

st.subheader("Resume comparison")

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
        st.markdown("**Original resume**")

        original_resume = st.text_area(
            "Original resume content",
            height=300,
            placeholder="Paste the candidate's original resume here...",
            label_visibility="collapsed"
        )

    with col2:
        st.markdown("**AI-rewritten resume**")

        rewritten_resume = st.text_area(
            "Rewritten resume content",
            height=300,
            placeholder="Paste the AI-tailored resume here...",
            label_visibility="collapsed"
        )

else:

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Original resume PDF**")

        original_pdf = st.file_uploader(
            "Upload original resume",
            type=["pdf"],
            key="original_pdf"
        )

    with col2:
        st.markdown("**AI-rewritten resume PDF**")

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

    st.header("Analysis overview")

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

    # ---------- METRICS ----------

    metric1, metric2, metric3, metric4 = st.columns(4)

    metric1.metric(
        "Total claims",
        total_claims
    )

    metric2.metric(
        "Supported claims",
        supported_count
    )

    metric3.metric(
        "Claims requiring review",
        review_count
    )

    metric4.metric(
        "Inflation alerts",
        flagged_count
    )

    st.caption(
        "A claim requiring review is not necessarily false. "
        "It means the available source evidence does not establish it "
        "or an inflation check has flagged it."
    )

    st.divider()

    # ---------- CLAIM-LEVEL RESULTS ----------

    st.header("Claim-by-claim analysis")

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

        with st.container(border=True):

            st.subheader(f"Claim {index}")

            st.markdown(f"**{claim}**")

            label = verdict_labels.get(
                verdict,
                verdict.replace("_", " ").title()
            )

            if verdict == "supported" and not item["inflation_detected"]:
                st.success(f"✓ {label}")

            elif verdict == "supported":
                st.warning(
                    f"⚠ {label} — inflation check requires review"
                )

            else:
                st.warning(f"⚠ {label}")

            # ---------- EXPLANATION ----------

            st.markdown("**Explanation**")

            st.write(item["explanation"])

            # ---------- INFLATION FLAGS ----------

            if inflation_flags:

                st.markdown("**Inflation detected**")

                for category, values in inflation_flags.items():

                    category_name = category.replace(
                        "_", " "
                    ).title()

                    if isinstance(values, list):
                        st.warning(
                            f"{category_name}: {', '.join(values)}"
                        )
                    else:
                        st.warning(category_name)

            else:

                st.caption("No inflation detected by current rule-based checks.")

            # ---------- EVIDENCE ----------

            st.markdown("**Best matching source evidence**")

            best_evidence = item.get("best_evidence")

            if best_evidence:
                similarity = best_evidence.get("similarity")

                st.info(
                    f"Original resume: {best_evidence['evidence']}"
                )

                if similarity is not None:
                    st.caption(
                        f"Similarity score: {similarity:.3f} "
                        "· NLI assessment: "
                        f"{best_evidence['nli_label'].title()}"
                    )

            else:
                st.info(
                    "No sufficiently relevant source evidence "
                    "was retrieved."
                )

            if evidence_items:
                with st.expander(
                    f"View all retrieved evidence ({len(evidence_items)})"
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
                            f"**Evidence {evidence_index} "
                            f"— Similarity: {similarity_text}**"
                        )

                        st.write(evidence["evidence"])

                        st.write(
                            f"**NLI result:** "
                            f"{evidence['nli_label'].title()}"
                        )

                        st.write("**NLI confidence scores**")
                        st.json(evidence["nli_scores"])

                        if evidence_index < len(evidence_items):
                            st.divider()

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
