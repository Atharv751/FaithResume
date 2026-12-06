
import spacy
import numpy as np
from sentence_transformers import SentenceTransformer


class EvidenceMatcher:
    """
    Finds the most semantically relevant sentences in an
    original resume for each rewritten resume claim.
    """

    def __init__(
        self,
        model_name="all-MiniLM-L6-v2",
        threshold=0.35
    ):
        self.model = SentenceTransformer(model_name)
        self.nlp = spacy.load("en_core_web_sm")
        self.threshold = threshold

    def split_sentences(self, text):
        """Split original resume text into sentences."""

        if not text or not text.strip():
            return []

        doc = self.nlp(text)

        return [
            sentence.text.strip()
            for sentence in doc.sents
            if sentence.text.strip()
        ]

    def match_claims(self, claims, source_text, top_k=3):
        """
        Find the top matching source sentences for each claim.

        Returns ranked evidence and similarity scores.
        """

        if not source_text or not source_text.strip():
            return {
                claim: []
                for claim in claims
            }

        sentences = self.split_sentences(source_text)

        if not sentences:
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

        # Encode all source sentences once.
        source_embeddings = self.model.encode(
            sentences,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Encode all claims together.
        claim_embeddings = self.model.encode(
            valid_claims,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Cosine similarity because embeddings are normalized.
        similarity_matrix = np.matmul(
            claim_embeddings,
            source_embeddings.T
        )

        results = {}

        for index, claim in enumerate(valid_claims):

            scores = similarity_matrix[index]

            # Get the indices of the highest similarity scores.
            ranked_indices = np.argsort(scores)[::-1][:top_k]

            matches = []

            for sentence_index in ranked_indices:
                score = float(scores[sentence_index])

                if score >= self.threshold:
                    matches.append({
                        "evidence": sentences[sentence_index],
                        "similarity": round(score, 4),
                        "above_threshold": True
                    })

            # Add a placeholder only if no evidence passed the threshold.
            if not matches:
                matches = [{
                    "evidence": None,
                    "similarity": None,
                    "above_threshold": False,
                    "message": "No relevant evidence found in the source resume."
                }]

            results[claim] = matches

        return results


if __name__ == "__main__":

    original_resume = (
        "Developed a Python application for automating data cleaning. "
        "Worked with SQL databases to organize customer information. "
        "Collaborated with three developers on the project."
    )

    rewritten_claims = [
        "Developed a Python application.",
        "Automated data cleaning.",
        "Led a team of ten engineers.",
        "Reduced processing time by 40%."
    ]

    print("Loading evidence matching model...")

    matcher = EvidenceMatcher()

    results = matcher.match_claims(
        rewritten_claims,
        original_resume,
        top_k=2
    )

    print("\nEVIDENCE MATCHING RESULTS")
    print("=" * 60)

    for claim, matches in results.items():

        print(f"\nClaim: {claim}")

        for match in matches:
            print(f"Evidence: {match['evidence']}")
            print(f"Similarity: {match['similarity']}")
            print(f"Above threshold: {match['above_threshold']}")

            if "message" in match:
                print(f"Message: {match['message']}")

            print("-" * 40)
