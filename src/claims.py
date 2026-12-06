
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
    "analyze", "analysed", "analyzed"
}



def clean_claim(text):
    """Remove unwanted conjunctions and punctuation at boundaries."""
    text = text.strip()

    text = re.sub(r"^[,;.\s]+", "", text)
    text = re.sub(r"[,;.\s]+$", "", text)
    text = re.sub(r"\b(and|or|then)\s*$", "", text, flags=re.I)
    text = re.sub(r"^(and|or|then)\s+", "", text, flags=re.I)

    return text.strip(" ,;.")


def extract_claims(text):
    """Extract approximate claims from a resume bullet."""

    if not text or not text.strip():
        return []

    doc = nlp(text)
    claims = []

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
                if token.lemma_.lower() in ACTION_VERBS
                or token.text.lower() in ACTION_VERBS
            ]

            if len(action_positions) <= 1:
                claims.append(clean_claim(segment))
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

            # Split independent outcomes into separate claims.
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

            # Otherwise, preserve directly coordinated actions
            # that share an object.
            shared_object = False

            for first, second in zip(
                action_positions, action_positions[1:]
            ):
                between = segment_doc[first + 1:second]
                between_text = " ".join(
                    token.text.lower() for token in between
                )

                if (
                    "and" in between_text
                    and "," not in between_text
                ):
                    shared_object = True
                    break

            if shared_object:
                claims.append(clean_claim(segment))
                continue


            for first, second in zip(
                action_positions, action_positions[1:]
            ):
                between = segment_doc[first + 1:second]
                between_text = " ".join(
                    token.text.lower() for token in between
                )

                if (
                    "and" in between_text
                    and "," not in between_text
                ):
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
                    first_part = segment_doc[start:position].text
                    first_part = clean_claim(first_part)

                    if first_part:
                        claims.append(first_part)

                    start = position

            remaining = clean_claim(segment_doc[start:].text)

            if remaining:
                claims.append(remaining)

    return claims


if __name__ == "__main__":

    examples = [
        "Managed a team of 5 engineers, built a Python application, and improved performance by 30%.",
        "Built and deployed a Python application.",
        "Developed a dashboard; deployed it on AWS.",
        "Designed a website."
    ]

    for example in examples:
        print(f"\nInput: {example}")
        print("Claims:")

        for index, claim in enumerate(
            extract_claims(example), start=1
        ):
            print(f"{index}. {claim}")
