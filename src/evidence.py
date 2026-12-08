
import re
import unicodedata

import numpy as np
import spacy
from sentence_transformers import SentenceTransformer


class EvidenceMatcher:
    """
    Retrieves relevant evidence units from an original resume.

    Bullet points are treated as independent evidence units.
    Wrapped lines belonging to the same bullet are joined.
    Unbulleted prose is split into sentences.
    """


    SECTION_HEADINGS = {
        "education",
        "work experience",
        "experience",
        "professional experience",
        "projects",
        "skills",
        "technical skills",
        "leadership & achievements",
        "leadership and achievements",
        "achievements",
        "certifications",
        "interests",
        "summary",
        "professional summary",
    }


    BULLET_PATTERN = re.compile(r"^[•▪◦●]\s*")

    DATE_PATTERN = re.compile(
        r"\b(?:"
        r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|"
        r"may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|"
        r"sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?"
        r")\b|\b20\d{2}\b",
        re.IGNORECASE,
    )

    def __init__(
        self,
        model_name="all-MiniLM-L6-v2",
        threshold=0.35,
    ):
        self.model = SentenceTransformer(model_name)
        self.nlp = spacy.load("en_core_web_sm")
        self.threshold = threshold

    @staticmethod
    def normalize_text(text):
        """Normalize PDF ligatures and line-break hyphenation."""

        text = unicodedata.normalize("NFKC", text)

        text = re.sub(
            r"(?<=[A-Za-z])-\s*\n\s*(?=[a-z])",
            "",
            text,
        )

        return text

    @classmethod
    def is_metadata_line(cls, line):
        """
        Identify common non-evidence resume lines.

        These are structural heuristics, not candidate-specific rules.
        """

        cleaned = line.strip()

        if not cleaned:
            return True

        if cleaned.lower() in cls.SECTION_HEADINGS:
            return True

        if re.fullmatch(r"[\d\s+().|,/–-]+", cleaned):
            return True

        if re.search(r"\b[\w.+-]+@[\w.-]+\.\w+\b", cleaned):
            return True

        if re.search(
            r"https?://|www\.|linkedin|github",
            cleaned,
            re.IGNORECASE,
        ):
            return True

        if re.search(r"\b\d{10}\b", cleaned):
            return True

        # Short date-bearing lines are commonly employment or education
        # metadata. Longer descriptive text is retained for review.
        if len(cleaned) < 180 and cls.DATE_PATTERN.search(cleaned):
            return True

        return False

    def split_sentences(self, text):
        """
        Split resume text into evidence units.

        Bullet boundaries take priority. Continuation lines are joined
        to their bullet unless they appear to be metadata.
        """

        if not text or not text.strip():
            return []

        text = self.normalize_text(text)

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        evidence_units = []
        current_bullet = None
        standalone_lines = []
        in_skills_section = False

        def flush_bullet():
            nonlocal current_bullet

            if current_bullet:
                cleaned = re.sub(
                    r"\s+",
                    " ",
                    current_bullet,
                ).strip()

                if cleaned:
                    evidence_units.append(cleaned)

            current_bullet = None

        def flush_standalone():
            nonlocal standalone_lines

            if standalone_lines:
                block = " ".join(standalone_lines)
                doc = self.nlp(block)

                for sentence in doc.sents:
                    cleaned = sentence.text.strip()

                    has_verb = any(
                        token.pos_ in {"VERB", "AUX"}
                        for token in sentence
                    )

                    if (
                        cleaned
                        and has_verb
                        and not self.is_metadata_line(cleaned)
                    ):
                        evidence_units.append(cleaned)

            standalone_lines = []

        for line in lines:
            normalized_line = line.lower().strip()

            # Section headings create clear document boundaries.
            if normalized_line in self.SECTION_HEADINGS:
                flush_bullet()
                flush_standalone()

                in_skills_section = normalized_line in {
                    "skills",
                    "technical skills",
                }
                continue

            # Skill lists are not treated as evidence sentences.
            if in_skills_section:
                continue

            is_bullet = bool(self.BULLET_PATTERN.match(line))

            if is_bullet:
                flush_standalone()
                flush_bullet()

                current_bullet = self.BULLET_PATTERN.sub(
                    "",
                    line,
                ).strip()

            elif current_bullet is not None:
                if self.is_metadata_line(line):
                    doc = self.nlp(line)

                    has_verb = any(
                        token.pos_ in {"VERB", "AUX"}
                        for token in doc
                    )

                    if has_verb:
                        current_bullet += " " + line
                    else:
                        flush_bullet()
                        flush_standalone()
                else:
                    current_bullet += " " + line
            else:
                if self.is_metadata_line(line):
                    flush_standalone()
                    continue

                # Detect standalone heading-like lines using grammatical structure.
                doc = self.nlp(line)

                has_verb = any(
                    token.pos_ in {"VERB", "AUX"}
                    for token in doc
                )

                if not has_verb and not standalone_lines:
                    continue

                standalone_lines.append(line)

        flush_bullet()
        flush_standalone()

        # Preserve order while removing exact duplicates.
        return list(dict.fromkeys(evidence_units))

    def match_claims(self, claims, source_text, top_k=3):
        """Retrieve ranked evidence for each rewritten claim."""

        if not source_text or not source_text.strip():
            return {
                claim: []
                for claim in claims
            }

        evidence_units = self.split_sentences(source_text)

        if not evidence_units:
            return {
                claim: []
                for claim in claims
            }

        valid_claims = [
            claim for claim in claims
            if claim and claim.strip()
        ]

        if not valid_claims:
            return {}

        source_embeddings = self.model.encode(
            evidence_units,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        claim_embeddings = self.model.encode(
            valid_claims,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        similarity_matrix = np.matmul(
            claim_embeddings,
            source_embeddings.T,
        )

        results = {}

        for index, claim in enumerate(valid_claims):
            scores = similarity_matrix[index]
            ranked_indices = np.argsort(scores)[::-1][:top_k]

            matches = []

            for evidence_index in ranked_indices:
                score = float(scores[evidence_index])

                if score >= self.threshold:
                    matches.append({
                        "evidence": evidence_units[evidence_index],
                        "similarity": round(score, 4),
                        "above_threshold": True,
                    })

            if not matches:
                matches = [{
                    "evidence": None,
                    "similarity": None,
                    "above_threshold": False,
                    "message": "No relevant evidence found in the source resume.",
                }]

            results[claim] = matches

        return results
