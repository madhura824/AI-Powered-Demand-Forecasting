import json
import re
import unicodedata

from app.services.llm_service import LLMService


class EvidenceProcessor:

    def __init__(self):
        self.llm_service = LLMService()

    # =====================================================
    # MAIN PROCESS
    # =====================================================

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

        # -------------------------------------------------
        # Build source objects
        # -------------------------------------------------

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

        # -------------------------------------------------
        # Build source context
        # -------------------------------------------------

        source_context_parts = []

        for source in sources:

            source_context_parts.append(
                f"""
SOURCE INDEX: {source["source_index"]}

SOURCE TEXT START
{source["text"]}
SOURCE TEXT END

SOURCE METADATA START
{json.dumps(
    source["metadata"],
    ensure_ascii=False
)}
SOURCE METADATA END

RETRIEVAL DISTANCE:
{source["retrieval_distance"]}

==================================================
"""
            )

        source_context = "".join(
            source_context_parts
        )

        # -------------------------------------------------
        # LLM prompt
        # -------------------------------------------------

        prompt = f"""
You are an enterprise research evidence extraction system.

Your job is to extract factual evidence from the provided
source texts for the given research question.

Research Question:
{research_question}

SOURCE MATERIAL:
{source_context}

==================================================
STRICT EVIDENCE RULES
==================================================

1. Evidence MUST come directly from SOURCE TEXT.

2. Evidence MUST be copied from exactly ONE source.

3. Evidence MUST be a contiguous passage from that source.

4. DO NOT paraphrase the evidence.

5. DO NOT summarize the evidence.

6. DO NOT rewrite the evidence.

7. DO NOT combine sentences from different sources.

8. DO NOT use SOURCE METADATA as evidence.

9. DO NOT use RETRIEVAL DISTANCE as evidence.

10. DO NOT use your prior knowledge.

11. DO NOT infer facts that are not explicitly stated.

12. The claim must be supported by the quoted evidence.

13. The claim may be a concise paraphrase of the evidence,
    but it MUST NOT be broader or stronger than the evidence.

14. If the evidence says "may improve", do not claim "improves".

15. If the evidence says "associated with", do not claim
    "causes".

16. If the evidence says "can", do not claim "will".

17. Do not introduce quantitative values that are absent
    from the evidence.

18. If the claim contains a number, percentage, year,
    measurement, increase, decrease, comparison, or other
    quantitative value, that information MUST appear in
    the evidence.

19. A bibliography/reference entry is NOT evidence.

20. Citation-only text is NOT evidence.

21. Examples of invalid evidence include:

    "[5]"
    "[6]"
    "[8]"
    "See reference [5]"
    "See references [5,6]"
    "Author et al."
    "Smith et al. [5]"

22. If a source only mentions another paper, do not claim
    that the referenced paper produced a particular finding.

23. Do not infer a finding from a citation.

24. Avoid duplicate claims.

25. Only return supported evidence.

26. If there is insufficient evidence, do not return an item.

27. Confidence must be between 0 and 1.

==================================================
VERY IMPORTANT OUTPUT RULE
==================================================

Return ONLY the JSON array.

DO NOT write:

"Here is the JSON"

"Based on the sources..."

"I found the following evidence..."

DO NOT use Markdown code fences.

The first character of your response must be '['.

The last character of your response must be ']'.

==================================================
OUTPUT FORMAT
==================================================

[
    {{
        "source_index": 0,
        "claim": "Concise factual claim",
        "evidence": "Exact contiguous passage copied from the source",
        "evidence_type": "research_finding",
        "supported": true,
        "confidence": 0.95,
        "reason": "Short explanation of why the evidence supports the claim"
    }}
]

If no valid evidence exists, return:

[]
"""

        # -------------------------------------------------
        # ONE LLM CALL
        # -------------------------------------------------

        response = self.llm_service.generate(
            prompt
        )

        # -------------------------------------------------
        # PARSE RESPONSE
        # -------------------------------------------------

        parsed = self._parse_response(
            response
        )

        # -------------------------------------------------
        # DETERMINISTIC VALIDATION
        # -------------------------------------------------

        return self._normalize(
            parsed,
            research_question,
            sources
        )

    # =====================================================
    # PARSE LLM RESPONSE
    # =====================================================

    def _parse_response(
        self,
        response
    ):

        if not isinstance(
            response,
            str
        ):
            print(
                "EvidenceProcessor: "
                "LLM response is not a string."
            )

            return []

        response = response.strip()

        if not response:
            print(
                "EvidenceProcessor: "
                "LLM returned empty response."
            )

            return []

        # -------------------------------------------------
        # First attempt:
        # Direct JSON parsing
        # -------------------------------------------------

        try:

            parsed = json.loads(
                response
            )

            return self._convert_to_list(
                parsed
            )

        except json.JSONDecodeError:
            pass

        # -------------------------------------------------
        # Remove Markdown fences
        # -------------------------------------------------

        cleaned = re.sub(
            r"```(?:json)?",
            "",
            response,
            flags=re.IGNORECASE
        )

        cleaned = cleaned.replace(
            "```",
            ""
        ).strip()

        # -------------------------------------------------
        # Second attempt
        # -------------------------------------------------

        try:

            parsed = json.loads(
                cleaned
            )

            return self._convert_to_list(
                parsed
            )

        except json.JSONDecodeError:
            pass

        # -------------------------------------------------
        # Third attempt:
        # Extract JSON array from surrounding text
        #
        # Handles:
        #
        # "Here is the evidence:"
        #
        # [
        #   {...}
        # ]
        # -------------------------------------------------

        parsed = self._extract_json_array(
            response
        )

        if parsed is not None:

            return self._convert_to_list(
                parsed
            )

        # -------------------------------------------------
        # Parsing failed
        # -------------------------------------------------

        print(
            "EvidenceProcessor: "
            "Failed to parse LLM response."
        )

        print(
            "\nRaw LLM response:\n"
        )

        print(
            response
        )

        return []

    # =====================================================
    # EXTRACT JSON ARRAY
    # =====================================================

    def _extract_json_array(
        self,
        response: str
    ):
        """
        Extract a valid JSON array from an LLM response
        that may contain explanatory text.

        Example:

        Based on the sources:

        [
            {...}
        ]

        """

        decoder = json.JSONDecoder()

        # Find every possible '[' and attempt to decode
        # JSON starting from that position.

        for match in re.finditer(
            r"\[",
            response
        ):

            start = match.start()

            candidate = response[
                start:
            ]

            try:

                parsed, _ = decoder.raw_decode(
                    candidate
                )

                if isinstance(
                    parsed,
                    list
                ):

                    return parsed

            except json.JSONDecodeError:
                continue

        return None

    # =====================================================
    # CONVERT PARSED RESULT TO LIST
    # =====================================================

    def _convert_to_list(
        self,
        parsed
    ):

        if isinstance(
            parsed,
            list
        ):

            return [
                item
                for item in parsed
                if isinstance(
                    item,
                    dict
                )
            ]

        if isinstance(
            parsed,
            dict
        ):

            return [parsed]

        return []

    # =====================================================
    # TEXT NORMALIZATION
    # =====================================================

    def _normalize_text(
        self,
        text: str
    ) -> str:

        if not isinstance(
            text,
            str
        ):
            return ""

        # -------------------------------------------------
        # Unicode normalization
        # -------------------------------------------------

        text = unicodedata.normalize(
            "NFKC",
            text
        )

        # -------------------------------------------------
        # Replace special spaces
        # -------------------------------------------------

        text = text.replace(
            "\u00a0",
            " "
        )

        text = text.replace(
            "\u2007",
            " "
        )

        text = text.replace(
            "\u202f",
            " "
        )

        # -------------------------------------------------
        # Smart quotes
        # -------------------------------------------------

        text = text.replace(
            "\u2018",
            "'"
        )

        text = text.replace(
            "\u2019",
            "'"
        )

        text = text.replace(
            "\u201c",
            '"'
        )

        text = text.replace(
            "\u201d",
            '"'
        )

        # -------------------------------------------------
        # Dashes
        # -------------------------------------------------

        text = text.replace(
            "\u2013",
            "-"
        )

        text = text.replace(
            "\u2014",
            "-"
        )

        # -------------------------------------------------
        # PDF ligatures
        # -------------------------------------------------

        ligatures = {
            "\ufb00": "ff",
            "\ufb01": "fi",
            "\ufb02": "fl",
            "\ufb03": "ffi",
            "\ufb04": "ffl",
            "\ufb05": "ft",
            "\ufb06": "st"
        }

        for old, new in ligatures.items():

            text = text.replace(
                old,
                new
            )

        # -------------------------------------------------
        # PDF word hyphenation
        #
        # forecast-
        # ing
        #
        # ->
        #
        # forecasting
        # -------------------------------------------------

        text = re.sub(
            r"(\w)-\s+(\w)",
            r"\1\2",
            text
        )

        # -------------------------------------------------
        # Normalize whitespace
        # -------------------------------------------------

        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip().lower()

    # =====================================================
    # CITATION-ONLY DETECTION
    # =====================================================

    def _is_reference_only(
        self,
        evidence: str
    ) -> bool:

        if not evidence:
            return True

        text = evidence.strip()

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

        # -------------------------------------------------
        # Pure numeric citation
        #
        # [5]
        # [5,6]
        # [5-7]
        # -------------------------------------------------

        pure_citation_pattern = re.compile(
            r"""
            ^
            (?:
                \d+
                |
                \d+\s*[-,]\s*\d+
                |
                \d+(?:\s*[-,]\s*\d+)+
            )
            $
            """,
            re.VERBOSE
        )

        if pure_citation_pattern.match(
            cleaned
        ):
            return True

        # -------------------------------------------------
        # Bracketed citation
        # -------------------------------------------------

        if re.fullmatch(
            r"(?:\[\s*\d+(?:\s*[-,]\s*\d+)*\s*\]\s*)+",
            text
        ):
            return True

        # -------------------------------------------------
        # Reference phrases
        # -------------------------------------------------

        reference_phrases = [
            "see reference",
            "see references",
            "reference [",
            "references [",
            "et al."
        ]

        lower_text = text.lower()

        if (
            len(cleaned.split()) <= 12
            and any(
                phrase in lower_text
                for phrase in reference_phrases
            )
        ):
            return True

        return False

    # =====================================================
    # EVIDENCE MUST EXIST IN SOURCE
    # =====================================================

    def _evidence_exists_in_source(
        self,
        evidence: str,
        source_text: str
    ) -> bool:

        normalized_evidence = (
            self._normalize_text(
                evidence
            )
        )

        normalized_source = (
            self._normalize_text(
                source_text
            )
        )

        if not normalized_evidence:
            return False

        if not normalized_source:
            return False

        return (
            normalized_evidence
            in normalized_source
        )

    # =====================================================
    # DEBUG EVIDENCE MISMATCH
    # =====================================================

    def _debug_evidence_mismatch(
        self,
        evidence: str,
        source_text: str
    ):

        normalized_evidence = (
            self._normalize_text(
                evidence
            )
        )

        normalized_source = (
            self._normalize_text(
                source_text
            )
        )

        print(
            "\n"
            "=========================================="
        )

        print(
            "EvidenceProcessor DEBUG"
        )

        print(
            "=========================================="
        )

        print(
            "\nOriginal evidence:"
        )

        print(
            repr(evidence)
        )

        print(
            "\nNormalized evidence:"
        )

        print(
            repr(
                normalized_evidence
            )
        )

        print(
            "\nSource length:"
        )

        print(
            len(
                normalized_source
            )
        )

        words = (
            normalized_evidence
            .split()
        )

        if not words:
            return

        # -------------------------------------------------
        # Try multiple lengths
        # -------------------------------------------------

        search_lengths = [
            8,
            5,
            3
        ]

        for length in search_lengths:

            if len(words) < length:
                continue

            search_phrase = " ".join(
                words[:length]
            )

            position = (
                normalized_source.find(
                    search_phrase
                )
            )

            if position >= 0:

                start = max(
                    0,
                    position - 200
                )

                end = min(
                    len(normalized_source),
                    position + 1200
                )

                print(
                    f"\nPossible source location "
                    f"(first {length} words):"
                )

                print(
                    normalized_source[
                        start:end
                    ]
                )

                return

        print(
            "\nCould not locate the beginning "
            "of the evidence in the source."
        )

    # =====================================================
    # TOKENIZATION
    # =====================================================

    def _tokens(
        self,
        text: str
    ) -> set[str]:

        normalized = (
            self._normalize_text(
                text
            )
        )

        return set(
            re.findall(
                r"\b[a-z0-9]+\b",
                normalized
            )
        )

    # =====================================================
    # CLAIM TOKEN NORMALIZATION
    # =====================================================

    def _claim_tokens(
        self,
        text: str
    ) -> set[str]:

        tokens = self._tokens(
            text
        )

        # -------------------------------------------------
        # Common English stopwords
        #
        # These should not be required for alignment.
        # -------------------------------------------------

        stopwords = {
            "a",
            "an",
            "and",
            "are",
            "as",
            "at",
            "be",
            "by",
            "for",
            "from",
            "has",
            "have",
            "in",
            "is",
            "it",
            "its",
            "of",
            "on",
            "or",
            "that",
            "the",
            "their",
            "this",
            "to",
            "was",
            "were",
            "with",
            "which",
            "than",
            "into",
            "through",
            "using"
        }

        return {
            token
            for token in tokens
            if token not in stopwords
        }

    # =====================================================
    # TOKEN MATCHING
    # =====================================================

    def _token_matches(
        self,
        claim_token: str,
        evidence_tokens: set[str]
    ) -> bool:

        if claim_token in evidence_tokens:
            return True

        # -------------------------------------------------
        # Handle common morphological variants
        #
        # forecast / forecasting
        # increase / increased
        # model / models
        # strategy / strategies
        # -------------------------------------------------

        for token in evidence_tokens:

            if (
                len(claim_token) >= 6
                and len(token) >= 6
            ):

                if (
                    claim_token.startswith(token[:6])
                    or token.startswith(claim_token[:6])
                ):
                    return True

        return False

    # =====================================================
    # CLAIM / EVIDENCE ALIGNMENT
    # =====================================================

    def _claim_evidence_aligned(
        self,
        claim: str,
        evidence: str
    ) -> bool:

        claim_tokens = (
            self._claim_tokens(
                claim
            )
        )

        evidence_tokens = (
            self._tokens(
                evidence
            )
        )

        if not claim_tokens:
            return False

        if not evidence_tokens:
            return False

        # -------------------------------------------------
        # Count grounded claim tokens
        # -------------------------------------------------

        matched_tokens = 0

        for claim_token in claim_tokens:

            if self._token_matches(
                claim_token,
                evidence_tokens
            ):
                matched_tokens += 1

        overlap_ratio = (
            matched_tokens
            /
            len(claim_tokens)
        )

        # -------------------------------------------------
        # Require reasonable grounding
        #
        # Lower than the previous 0.65 because claims are
        # allowed to be concise paraphrases.
        # -------------------------------------------------

        if overlap_ratio < 0.50:
            return False

        # -------------------------------------------------
        # Stronger semantic/inferential words
        #
        # These words must appear in the evidence if they
        # are used by the claim.
        # -------------------------------------------------

        inferential_terms = {

            "interdisciplinary",

            "significant",
            "significantly",

            "effective",
            "efficient",

            "superior",
            "better",
            "worse",

            "advantage",
            "advantages",

            "limitation",
            "limitations",

            "impact",
            "impacts",
            "impactful",

            "benefit",
            "benefits",

            "improve",
            "improves",
            "improved",
            "improvement",

            "increase",
            "increases",
            "increased",

            "decrease",
            "decreases",
            "decreased",

            "revolutionary",
            "innovative",
            "advanced",

            "successful",
            "successfully",

            "accurate",
            "accuracy",

            "agile",

            "dynamic"
        }

        claim_lower = (
            self._normalize_text(
                claim
            )
        )

        evidence_lower = (
            self._normalize_text(
                evidence
            )
        )

        for term in inferential_terms:

            # Word-boundary matching rather than:
            #
            # "impact" in "impacts"
            #
            # which can create incorrect matches.

            term_pattern = (
                r"\b"
                + re.escape(term)
                + r"\b"
            )

            if re.search(
                term_pattern,
                claim_lower
            ):

                if not re.search(
                    term_pattern,
                    evidence_lower
                ):

                    return False

        return True

    # =====================================================
    # QUANTITATIVE VALUES
    # =====================================================

    def _quantitative_values(
        self,
        text: str
    ) -> set[str]:

        normalized = (
            self._normalize_text(
                text
            )
        )

        return set(
            re.findall(
                r"""
                \b
                \d+(?:\.\d+)?
                (?:\s*
                    (?:
                        %
                        |
                        percent
                        |
                        percentage
                        |
                        million
                        |
                        billion
                        |
                        thousand
                    )
                )?
                \b
                """,
                normalized,
                re.VERBOSE
            )
        )

    # =====================================================
    # QUANTITATIVE CLAIM VALIDATION
    # =====================================================

    def _quantitative_claim_supported(
        self,
        claim: str,
        evidence: str
    ) -> bool:

        claim_values = (
            self._quantitative_values(
                claim
            )
        )

        if not claim_values:
            return True

        evidence_values = (
            self._quantitative_values(
                evidence
            )
        )

        return claim_values.issubset(
            evidence_values
        )

    # =====================================================
    # CLAIM QUALITY VALIDATION
    # =====================================================

    def _claim_is_valid(
        self,
        claim: str
    ) -> bool:

        if not claim:
            return False

        # -------------------------------------------------
        # Reject claims that are obviously too short
        # -------------------------------------------------

        if len(
            claim.split()
        ) < 3:

            return False

        # -------------------------------------------------
        # Reject claims ending in citation-only content
        # -------------------------------------------------

        if self._is_reference_only(
            claim
        ):
            return False

        return True

    # =====================================================
    # NORMALIZE AND VALIDATE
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

            if not isinstance(
                item,
                dict
            ):
                continue

            # -------------------------------------------------
            # Supported flag
            # -------------------------------------------------

            supported = item.get(
                "supported",
                False
            )

            if supported is not True:

                print(
                    "EvidenceProcessor: "
                    "Rejected unsupported item."
                )

                continue

            # -------------------------------------------------
            # Basic fields
            # -------------------------------------------------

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

            # -------------------------------------------------
            # Required fields
            # -------------------------------------------------

            if not self._claim_is_valid(
                claim
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected invalid claim."
                )

                continue

            if not evidence:

                print(
                    "EvidenceProcessor: "
                    "Rejected empty evidence."
                )

                continue

            # -------------------------------------------------
            # Source index validation
            # -------------------------------------------------

            if (
                not isinstance(
                    source_index,
                    int
                )
                or isinstance(
                    source_index,
                    bool
                )
                or source_index < 0
                or source_index >= len(
                    sources
                )
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected invalid source_index."
                )

                continue

            source_data = sources[
                source_index
            ]

            source_text = source_data[
                "text"
            ]

            # -------------------------------------------------
            # REJECTION 1:
            # Reference-only evidence
            # -------------------------------------------------

            if self._is_reference_only(
                evidence
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected reference-only evidence."
                )

                continue

            # -------------------------------------------------
            # REJECTION 2:
            # Evidence must exist in source
            # -------------------------------------------------

            if not self._evidence_exists_in_source(
                evidence,
                source_text
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected evidence not present "
                    "in source text."
                )

                self._debug_evidence_mismatch(
                    evidence,
                    source_text
                )

                continue

            # -------------------------------------------------
            # REJECTION 3:
            # Claim/evidence alignment
            # -------------------------------------------------

            if not self._claim_evidence_aligned(
                claim,
                evidence
            ):

                print(
                    "EvidenceProcessor: "
                    "Rejected claim/evidence mismatch."
                )

                print(
                    f"Claim: {claim}"
                )

                print(
                    f"Evidence: {evidence}"
                )

                continue

            # -------------------------------------------------
            # REJECTION 4:
            # Quantitative support
            # -------------------------------------------------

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

            # -------------------------------------------------
            # Confidence
            # -------------------------------------------------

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

                print(
                    "EvidenceProcessor: "
                    "Rejected invalid confidence."
                )

                continue

            confidence = min(
                confidence,
                1.0
            )

            # -------------------------------------------------
            # Source metadata
            # -------------------------------------------------

            metadata = source_data[
                "metadata"
            ]

            if not isinstance(
                metadata,
                dict
            ):
                metadata = {}

            document_id = metadata.get(
                "document_id"
            )

            chunk_id = metadata.get(
                "chunk_id"
            )

            # -------------------------------------------------
            # Deduplication
            # -------------------------------------------------

            evidence_key = (
                research_question
                .strip()
                .lower(),

                claim
                .strip()
                .lower(),

                document_id,

                chunk_id
            )

            if evidence_key in seen:

                continue

            seen.add(
                evidence_key
            )

            # -------------------------------------------------
            # Final normalized object
            # -------------------------------------------------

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