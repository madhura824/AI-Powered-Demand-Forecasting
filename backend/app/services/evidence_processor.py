import json
import re

from app.services.llm_service import LLMService


class EvidenceProcessor:

    def __init__(self):
        self.llm_service = LLMService()

    def process(
        self,
        research_question: str,
        retrieval_results: dict
    ) -> list[dict]:

        documents = retrieval_results.get(
            "documents",
            [[]]
        )[0]

        metadatas = retrieval_results.get(
            "metadatas",
            [[]]
        )[0]

        distances = retrieval_results.get(
            "distances",
            [[]]
        )[0]

        if not documents:
            return []

        # -----------------------------------------
        # Build source objects
        # -----------------------------------------

        sources = []

        for index, document in enumerate(documents):

            metadata = (
                metadatas[index]
                if index < len(metadatas)
                else {}
            )

            distance = (
                distances[index]
                if index < len(distances)
                else None
            )

            sources.append({
                "source_index": index,
                "text": document,
                "metadata": metadata,
                "retrieval_distance": distance
            })

        # -----------------------------------------
        # Build source context
        # -----------------------------------------

        source_context = ""

        for source in sources:

            source_context += f"""
SOURCE {source["source_index"]}

Text:
{source["text"]}

Metadata:
{json.dumps(
    source["metadata"],
    ensure_ascii=False
)}

Retrieval Distance:
{source["retrieval_distance"]}

----------------------------------------
"""

        # -----------------------------------------
        # LLM prompt
        # -----------------------------------------

        prompt = f"""
You are an enterprise research evidence processor.

Your task is to extract ONLY evidence that is explicitly
supported by the provided source text.

Research Question:
{research_question}

SOURCES:
{source_context}

STRICT EVIDENCE RULES:

1. Evidence MUST be directly present in the source text.

2. The "evidence" field MUST be an exact quote or a
   contiguous passage copied from the source text.

3. DO NOT paraphrase the evidence field.

4. DO NOT use outside knowledge.

5. DO NOT infer facts.

6. DO NOT infer a finding merely because a citation/reference
   mentions another paper.

7. A bibliography/reference entry is NOT evidence.

8. Evidence such as:
   "[5]"
   "[6]"
   "[8] ..."
   "See reference [5]"
   or a bibliography citation alone MUST NOT be returned.

9. If the source only references another study, do NOT treat
   that reference as evidence of the referenced study's findings.

10. The claim MUST be directly supported by the quoted evidence.

11. Do not make the claim broader or stronger than the evidence.

12. Do not introduce quantitative values that are not explicitly
    present in the supporting evidence.

13. If a claim contains a number, percentage, measurement,
    increase/decrease, comparison, or other quantitative value,
    that information MUST be explicitly present in the evidence.

14. If a source contains insufficient evidence, return no item
    for that source.

15. Multiple evidence items may come from the same source only
    when they represent genuinely different findings.

16. Avoid duplicate claims.

17. Confidence must be between 0 and 1.

18. Only return supported evidence.

IMPORTANT:

If you cannot provide direct textual evidence for a claim,
DO NOT return the claim.

Return ONLY valid JSON.

Return an ARRAY using exactly this structure:

[
  {{
    "source_index": 0,
    "claim": "Concise factual claim",
    "evidence": "Exact supporting passage copied from the source",
    "evidence_type": "research_finding",
    "supported": true,
    "confidence": 0.95,
    "reason": "Short explanation of why the quoted evidence supports the claim"
  }}
]

If no valid evidence exists, return:

[]
"""

        # -----------------------------------------
        # ONE LLM CALL
        # -----------------------------------------

        response = self.llm_service.generate(prompt)

        parsed = self._parse_response(response)

        # -----------------------------------------
        # Deterministic validation
        # -----------------------------------------

        return self._normalize(
            parsed,
            research_question,
            sources
        )

    # =====================================================
    # Parse
    # =====================================================

    def _parse_response(self, response):

        if not isinstance(response, str):
            return []

        try:

            parsed = json.loads(response)

        except json.JSONDecodeError:

            print(
                "EvidenceProcessor: "
                "Failed to parse LLM response."
            )

            return []

        if isinstance(parsed, dict):
            return [parsed]

        if isinstance(parsed, list):

            return [
                item
                for item in parsed
                if isinstance(item, dict)
            ]

        return []

    # =====================================================
    # Text normalization
    # =====================================================

    def _normalize_text(self, text: str) -> str:

        text = text.lower()

        # Normalize whitespace
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    # =====================================================
    # Citation-only detection
    # =====================================================

    def _is_reference_only(self, evidence: str) -> bool:

        if not evidence:
            return True

        text = evidence.strip()

        # Remove common citation formatting
        cleaned = re.sub(
            r"[\[\]\(\),.;:\"'“”‘’]",
            " ",
            text
        )

        cleaned = re.sub(
            r"\s+",
            " ",
            cleaned
        ).strip()

        # Examples:
        # [5]
        # [6]
        # [8] Author et al.
        # 5. Author et al.
        citation_pattern = re.compile(
            r"""
            ^
            (?:
                \[\d+(?:\s*[-,]\s*\d+)*\]
                |
                \d+\.
            )
            \s*
            (?:
                [A-Za-z][A-Za-z\s,&.-]*
            )?
            $
            """,
            re.VERBOSE
        )

        if citation_pattern.match(cleaned):
            return True

        # Explicit reference-only phrases
        reference_phrases = [
            "see reference",
            "see references",
            "reference [",
            "references [",
            "et al.",
        ]

        # Very short citation-like text
        if (
            len(cleaned.split()) <= 8
            and any(
                phrase in cleaned
                for phrase in reference_phrases
            )
        ):
            return True

        return False

    # =====================================================
    # Evidence must exist in source
    # =====================================================

    def _evidence_exists_in_source(
        self,
        evidence: str,
        source_text: str
    ) -> bool:

        normalized_evidence = self._normalize_text(
            evidence
        )

        normalized_source = self._normalize_text(
            source_text
        )

        if not normalized_evidence:
            return False

        return normalized_evidence in normalized_source

    # =====================================================
    # Tokenization
    # =====================================================

    def _tokens(self, text: str) -> set[str]:

        return set(
            re.findall(
                r"\b[a-zA-Z0-9]+\b",
                text.lower()
            )
        )

    # =====================================================
    # Claim / Evidence alignment
    # =====================================================

    def _claim_evidence_aligned(
        self,
        claim: str,
        evidence: str
    ) -> bool:

        claim_tokens = self._tokens(claim)
        evidence_tokens = self._tokens(evidence)

        if not claim_tokens or not evidence_tokens:
            return False

        overlap = (
            claim_tokens.intersection(
                evidence_tokens
            )
        )

        overlap_ratio = (
            len(overlap) /
            len(claim_tokens)
        )

        # Most important claim terms should occur
        # in the evidence.
        return overlap_ratio >= 0.40

    # =====================================================
    # Quantitative claim validation
    # =====================================================

    def _quantitative_values(
        self,
        text: str
    ) -> set[str]:

        return set(
            re.findall(
                r"""
                \b\d+(?:\.\d+)?%?
                (?:\s*(?:%|percent|million|billion|thousand))?
                \b
                """,
                text.lower(),
                re.VERBOSE
            )
        )

    def _quantitative_claim_supported(
        self,
        claim: str,
        evidence: str
    ) -> bool:

        claim_values = self._quantitative_values(
            claim
        )

        if not claim_values:
            return True

        evidence_values = self._quantitative_values(
            evidence
        )

        return claim_values.issubset(
            evidence_values
        )

    # =====================================================
    # Normalize and validate
    # =====================================================

    def _normalize(
        self,
        extracted,
        research_question,
        sources
    ):

        normalized = []

        seen = set()

        for item in extracted:

            if not isinstance(item, dict):
                continue

            # -----------------------------------------
            # Basic fields
            # -----------------------------------------

            supported = item.get(
                "supported",
                False
            )

            if supported is not True:
                continue

            claim = str(
                item.get(
                    "claim",
                    ""
                )
            ).strip()

            evidence = str(
                item.get(
                    "evidence",
                    ""
                )
            ).strip()

            source_index = item.get(
                "source_index"
            )

            # -----------------------------------------
            # Required fields
            # -----------------------------------------

            if not claim:
                continue

            if not evidence:
                continue

            # -----------------------------------------
            # Source index validation
            # -----------------------------------------

            if (
                not isinstance(source_index, int)
                or isinstance(source_index, bool)
                or source_index < 0
                or source_index >= len(sources)
            ):
                continue

            source_data = sources[source_index]

            source_text = source_data["text"]

            # -----------------------------------------
            # REJECTION 1:
            # Reference-only evidence
            # -----------------------------------------

            if self._is_reference_only(evidence):

                print(
                    "EvidenceProcessor: "
                    "Rejected reference-only evidence."
                )

                continue

            # -----------------------------------------
            # REJECTION 2:
            # Evidence must exist in source
            # -----------------------------------------

            if not self._evidence_exists_in_source(
                evidence,
                source_text
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected evidence not present "
                    "in source text."
                )

                continue

            # -----------------------------------------
            # REJECTION 3:
            # Claim/evidence alignment
            # -----------------------------------------

            if not self._claim_evidence_aligned(
                claim,
                evidence
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected claim/evidence mismatch."
                )

                continue

            # -----------------------------------------
            # REJECTION 4:
            # Unsupported quantitative claim
            # -----------------------------------------

            if not self._quantitative_claim_supported(
                claim,
                evidence
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected unsupported "
                    "quantitative claim."
                )

                continue

            # -----------------------------------------
            # Confidence
            # -----------------------------------------

            try:

                confidence = float(
                    item.get(
                        "confidence",
                        0
                    )
                )

            except (
                TypeError,
                ValueError
            ):

                confidence = 0.0

            if confidence <= 0:
                continue

            confidence = min(
                confidence,
                1.0
            )

            # -----------------------------------------
            # Source metadata
            # -----------------------------------------

            metadata = source_data[
                "metadata"
            ]

            document_id = metadata.get(
                "document_id"
            )

            chunk_id = metadata.get(
                "chunk_id"
            )

            # -----------------------------------------
            # Deduplication
            # -----------------------------------------

            evidence_key = (
                research_question.strip().lower(),
                claim.strip().lower(),
                document_id,
                chunk_id
            )

            if evidence_key in seen:
                continue

            seen.add(evidence_key)

            # -----------------------------------------
            # Final normalized object
            # -----------------------------------------

            normalized.append({

                "research_question":
                    research_question,

                "claim":
                    claim,

                "evidence":
                    evidence,

                "evidence_type":
                    item.get(
                        "evidence_type",
                        "research_finding"
                    ),

                "confidence":
                    confidence,

                "validation": {

                    "supported":
                        True,

                    "reason":
                        item.get(
                            "reason",
                            ""
                        )
                },

                "source": {

                    "document_id":
                        document_id,

                    "title":
                        metadata.get(
                            "title"
                        ),

                    "authors":
                        metadata.get(
                            "authors",
                            []
                        ),

                    "page_number":
                        metadata.get(
                            "page_number"
                        ),

                    "source_url":
                        metadata.get(
                            "source_url"
                        ),

                    "chunk_id":
                        chunk_id,

                    "year":
                        metadata.get(
                            "year"
                        ),

                    "retrieval_distance":
                        source_data[
                            "retrieval_distance"
                        ]
                }
            })

        return normalized