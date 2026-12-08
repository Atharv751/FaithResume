
import re
import spacy

nlp = spacy.load("en_core_web_sm")

ACTION_VERBS = {
    "manage", "managed",
    "build", "built",
    "develop", "developed",
    "create", "created",
    "design", "designed",
    "deploy", "deployed",
    "improve", "improved",
    "increase", "increased",
    "reduce", "reduced",
    "lead", "led",
    "implement", "implemented",
    "automate", "automated",
    "optimize", "optimized",
    "analyse", "analyzed", "analyze", "analysed",
    "evaluate", "evaluated",
    "test", "tested",
    "configure", "configured",
    "classify", "classified",
    "report", "reported",
    "collaborate", "collaborated",
    "contribute", "contributed",
    "present", "presented",
    "work", "worked",
    "support", "supported",
    "own", "owned",
    "coordinate", "coordinated",
    "generate", "generated",
    "integrate", "integrated",
    "reduce", "reduced",
    "save", "saved",
    "optimize", "optimised",
    "use", "used"
}

SECTION_HEADINGS = {
    "education",
    "work experience",
    "experience",
    "professional experience",
    "projects",
    "skills",
    "technical skills",
    "leadership",
    "leadership and achievements",
    "achievements",
    "certifications",
    "contact",
    "summary",
    "profile"
}

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b", re.I)
URL_RE = re.compile(r"(https?://|www\.|linkedin\.com|github\.com)", re.I)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{8,}\d)(?!\d)")
DATE_RE = re.compile(
    r"\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"
    r"[a-z]*\s+\d{4}\b"
    r"|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
    r"|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"
    r"[a-z]*\s+\d{4}\b",
    re.I
)


def clean_claim(text):
    text = text.strip()
    text = re.sub(r"^[,;.\s•\-–—]+", "", text)
    text = re.sub(r"[,;.\s]+$", "", text)
    text = re.sub(r"\b(and|or|then)\s*$", "", text, flags=re.I)
    text = re.sub(r"^(and|or|then)\s+", "", text, flags=re.I)
    return text.strip(" ,;.")


def has_action_verb(text):
    doc = nlp(text)
    return any(
        token.lemma_.lower() in ACTION_VERBS
        or token.text.lower() in ACTION_VERBS
        for token in doc
    )


def is_metadata_line(line):
    cleaned = line.strip()
    normalised = re.sub(r"[^a-z ]", "", cleaned.lower()).strip()

    if not cleaned:
        return True

    if normalised in SECTION_HEADINGS:
        return True

    # Contact details should never become achievement claims.
    if EMAIL_RE.search(cleaned) or URL_RE.search(cleaned):
        return True

    if PHONE_RE.search(cleaned):
        return True

    # Employment date/location lines without an action are metadata.
    if DATE_RE.search(cleaned) and not has_action_verb(cleaned):
        return True

    if cleaned.lower() in {"offline", "remote", "hybrid"}:
        return True

    return False


def extract_claims(text):
    """Extract approximate claims while filtering common resume metadata."""

    if not text or not text.strip():
        return []

    # Preserve PDF line boundaries instead of treating the entire page
    # as one sentence.
    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
        if line.strip()
    ]

    candidate_blocks = []

    for line in lines:
        if is_metadata_line(line):
            continue

        is_bullet = bool(re.match(r"^[•●▪◦\-–—]\s*", line))
        line = clean_claim(line)

        if not line:
            continue

        # Detect wrapped continuation lines BEFORE checking for action verbs.
        is_continuation = (
            candidate_blocks
            and not is_bullet
            and line[0].islower()
        )

        if is_continuation:
            candidate_blocks[-1] += " " + line

        elif is_bullet or has_action_verb(line):
            candidate_blocks.append(line)
    claims = []

    for block in candidate_blocks:
        doc = nlp(block)

        for sentence in doc.sents:
            sentence_text = sentence.text.strip()
            if not sentence_text:
                continue

            segments = [
                part.strip()
                for part in sentence_text.split(";")
                if part.strip()
            ]

            for segment in segments:
                segment_doc = nlp(segment)

                action_positions = [
                    token.i
                    for token in segment_doc
                    if (
                        token.lemma_.lower() in ACTION_VERBS
                        or token.text.lower() in ACTION_VERBS
                    )
                    and not (
                        token.lemma_.lower() == "use"
                        and token.text.lower() == "using"
                    )
                ]

                if len(action_positions) <= 1:
                    claim = clean_claim(segment)
                    if claim:
                        claims.append(claim)
                    continue

                # Detect independent outcomes with different objects.
                independent_outcomes = []

                for first, second in zip(
                    action_positions, action_positions[1:]
                ):
                    first_action = segment_doc[first]
                    second_action = segment_doc[second]

                    if (
                        first_action.dep_ == "amod"
                        and second_action.dep_ == "amod"
                        and first_action.head != second_action.head
                        and second_action.head.dep_ == "conj"
                    ):
                        independent_outcomes.append(second)

                if independent_outcomes:
                    start = 0

                    for position in independent_outcomes:
                        claim = clean_claim(
                        segment_doc[start:position].text
                    )

                        if claim:
                            claims.append(claim)

                        start = position

                    remaining = clean_claim(
                        segment_doc[start:].text
                    )

                    if remaining:
                        claims.append(remaining)

                    continue

                shared_object = False

                for first, second in zip(
                    action_positions, action_positions[1:]
                ):
                    between = segment_doc[first + 1:second]
                    between_text = " ".join(
                        token.text.lower() for token in between
                    )

                    if "and" in between_text and "," not in between_text:
                        shared_object = True
                        break

                if shared_object:
                    claims.append(clean_claim(segment))
                    continue

                start = 0

                for position in action_positions[1:]:
                    preceding = segment_doc[max(0, position - 3):position]
                    preceding_text = " ".join(
                        token.text.lower() for token in preceding
                    )

                    if "," in preceding_text or "and" in preceding_text:
                        first_part = clean_claim(
                            segment_doc[start:position].text
                        )

                        if first_part:
                            claims.append(first_part)

                        start = position

                remaining = clean_claim(segment_doc[start:].text)

                if remaining:
                    claims.append(remaining)

    return claims


if __name__ == "__main__":
    sample = """
    Atharv Kumar | 8595966933 | Gmail | LinkedIn | GitHub
    EDUCATION
    B.Tech, Computer Science Engineering — Manipal University Jaipur
    WORK EXPERIENCE
    AI Engineer Intern — Ciena India Pvt. Ltd.
    18 May 2026 – 24 July 2026 | Offline
    • Configured and tested the Llama-based navigation system using MCP and REST APIs.
    • Evaluated GPT, Gemini and Claude models.
    """

    for index, claim in enumerate(extract_claims(sample), start=1):
        print(f"{index}. {claim}")
