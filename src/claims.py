
import re
import unicodedata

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
    "optimize", "optimized", "optimised",
    "analyse", "analyzed", "analyze", "analysed",
    "evaluate", "evaluated",
    "test", "tested",
    "configure", "configured",
    "classify", "classified",
    "report", "reported",
    "collaborate", "collaborated",
    "contribute", "contributed",
    "present", "presented",
    "process", "processed", "processes",
    "work", "worked",
    "support", "supported",
    "own", "owned",
    "coordinate", "coordinated",
    "generate", "generated",
    "integrate", "integrated",
    "save", "saved",
    "use", "used",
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
    "profile",
}

BULLET_PATTERN = re.compile(r"^[•●▪◦\-–—]\s*")

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b", re.I)
URL_RE = re.compile(
    r"(https?://|www\.|linkedin\.com|github\.com)",
    re.I,
)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{8,}\d)(?!\d)")

DATE_RE = re.compile(
    r"\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"
    r"[a-z]*\s+\d{4}\b"
    r"|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
    r"|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"
    r"[a-z]*\s+\d{4}\b",
    re.I,
)


def normalize_resume_text(text):
    """Normalize common PDF extraction artifacts."""

    text = unicodedata.normalize("NFKC", text)

    # Join words split by a PDF line-break hyphen, e.g. com- / pany.
    text = re.sub(
        r"(?<=[A-Za-z])-\s*\n\s*(?=[a-z])",
        "",
        text,
    )

    return text


def clean_claim(text):
    text = text.strip()
    text = re.sub(r"^[,;.\s•\-–—]+", "", text)
    text = re.sub(r"[,;.\s]+$", "", text)
    text = re.sub(r"\b(and|or|then)\s*$", "", text, flags=re.I)
    text = re.sub(r"^(and|or|then)\s+", "", text, flags=re.I)
    text = text.strip(" ,;.")
    return text[0].upper() + text[1:] if text else text


def has_action_verb(text):
    doc = nlp(text)

    return any(
        token.lemma_.lower() in ACTION_VERBS
        or token.text.lower() in ACTION_VERBS
        for token in doc
    )


def is_metadata_line(line):
    cleaned = line.strip()
    normalized = re.sub(
        r"[^a-z ]",
        "",
        cleaned.lower(),
    ).strip()

    if not cleaned:
        return True

    if normalized in SECTION_HEADINGS:
        return True

    if EMAIL_RE.search(cleaned) or URL_RE.search(cleaned):
        return True

    if PHONE_RE.search(cleaned):
        return True

    # Employment and education date lines are metadata when
    # they do not contain an achievement action.
    if DATE_RE.search(cleaned) and not has_action_verb(cleaned):
        return True

    if cleaned.lower() in {"offline", "remote", "hybrid"}:
        return True

    return False



def line_continues_previous(previous_line, current_line):
    """Detect wrapped lines, including uppercase PDF continuations."""

    if not previous_line:
        return False

    previous = previous_line.rstrip()

    # A completed sentence normally starts a new block.
    if previous.endswith((".", "!", "?")):
        return False

    # A PDF may wrap a sentence onto a line beginning with
    # either lowercase or uppercase text.
    return True



def build_candidate_blocks(text):
    """Build complete bullet or achievement blocks from resume lines."""

    text = normalize_resume_text(text)

    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
        if line.strip()
    ]

    blocks = []
    current_block = None
    previous_line = None
    in_skills_section = False

    def flush():
        nonlocal current_block, previous_line

        if current_block:
            cleaned = re.sub(r"\s+", " ", current_block).strip()

            if cleaned:
                blocks.append(cleaned)

        current_block = None
        previous_line = None

    for raw_line in lines:
        is_bullet = bool(BULLET_PATTERN.match(raw_line))
        line = BULLET_PATTERN.sub("", raw_line).strip()

        normalized_heading = re.sub(
            r"[^a-z ]",
            "",
            line.lower(),
        ).strip()

        # Track section boundaries explicitly.
        if normalized_heading in SECTION_HEADINGS:
            flush()

            in_skills_section = normalized_heading in {
                "skills",
                "technical skills",
            }
            continue

        # Skill lists describe capabilities, not achievements.
        if in_skills_section:
            continue

        if is_metadata_line(line):
            flush()
            continue

        if is_bullet:
            flush()
            current_block = line
            previous_line = line
            continue

        if current_block:
            if line_continues_previous(previous_line, line):
                current_block += " " + line
                previous_line = line
                continue

            flush()

        # Unbulleted achievement descriptions are retained.
        if has_action_verb(line):
            current_block = line
            previous_line = line

    flush()
    return blocks

def split_independent_coordinated_achievements(segment):
    """
    Split clearly independent achievements using dependency structure.

    Preserve:
    - coordinated verbs sharing an action group
    - dependent clauses such as 'reducing completion time'
    - supporting clauses such as 'supporting validation'

    Split:
    - separate coordinated noun/action outcomes
    - independent predicates with separate objects
    - a coordinated action attached to a nominal achievement head
    """

    doc = nlp(segment)
    split_positions = set()

    def is_action(token):
        return (
            token.lemma_.lower() in ACTION_VERBS
            or token.text.lower() in ACTION_VERBS
        )

    def has_direct_object(token):
        return any(
            child.dep_ in {"dobj", "obj"}
            for child in token.children
        )

    # Case 1: A preceding adverbial action has its own object,
    # followed by a separate root action with its own object.
    for token in doc:
        if (
            token.dep_ == "ROOT"
            and is_action(token)
            and has_direct_object(token)
        ):
            preceding_independent_action = any(
                is_action(other)
                and other.dep_ == "advcl"
                and other.head == token
                and has_direct_object(other)
                and other.i < token.i
                for other in doc
            )

            if preceding_independent_action:
                split_positions.add(token.idx)

    # Case 2: An action modifies a noun that is coordinated
    # with another noun, indicating a separate outcome.
    for token in doc:
        if not is_action(token):
            continue

        if (
            token.dep_ == "amod"
            and token.head.pos_ in {"NOUN", "PROPN"}
            and token.head.dep_ == "conj"
        ):
            split_positions.add(token.idx)

    # Case 3: A coordinated action attached to a nominal head
    # can represent a separate achievement.
    for token in doc:
        if (
            is_action(token)
            and token.pos_ == "VERB"
            and token.dep_ == "conj"
            and token.head.pos_ in {"NOUN", "PROPN"}
        ):
            split_positions.add(token.idx)

    if not split_positions:
        return [clean_claim(segment)]

    claims = []
    start = 0

    for position in sorted(split_positions):
        first_part = clean_claim(segment[start:position])

        if first_part:
            claims.append(first_part)

        start = position

    final_part = clean_claim(segment[start:])

    if final_part:
        claims.append(final_part)

    return claims

def extract_claims(text):
    """
    Extract approximate achievement claims from resume text.

    Bullet boundaries and sentence boundaries are preserved.
    Dependent actions are not split merely because they contain
    multiple action verbs.
    """

    if not text or not text.strip():
        return []

    candidate_blocks = build_candidate_blocks(text)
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
                segment_claims = (
                    split_independent_coordinated_achievements(segment)
                )

                claims.extend(
                    claim
                    for claim in segment_claims
                    if claim
                )

    # Preserve order while removing exact duplicates.
    return list(dict.fromkeys(claims))
