import json
import uuid

from app.services.llm_service import LLMService


class EvidenceComparator:

    def __init__(self):
        self.llm_service = LLMService()

    # =====================================================
    # PUBLIC METHOD
    # =====================================================

    def compare(
        self,
        research_question: str,
        evidence: list[dict]
    ) -> dict:

        comparison_id = str(uuid.uuid4())

        # -------------------------------------------------
        # No evidence
        # -------------------------------------------------

        if not evidence:

            return {
                "comparison_id": comparison_id,
                "research_question": research_question,

                "comparison": {
                    "overall_position":
                        "insufficient_evidence",

                    "coverage": {
                        "covered_aspects": [],
                        "missing_aspects": [
                            "No validated evidence was available."
                        ]
                    },

                    "agreements": [],
                    "disagreements": [],
                    "different_perspectives": []
                },

                "sources": []
            }

        # -------------------------------------------------
        # Build evidence context
        # -------------------------------------------------

        evidence_context = ""

        for index, item in enumerate(evidence):

            source = item.get(
                "source",
                {}
            )

            evidence_context += f"""
EVIDENCE {index}

Research Question:
{item.get("research_question", "")}

Claim:
{item.get("claim", "")}

Evidence:
{item.get("evidence", "")}

Evidence Type:
{item.get("evidence_type", "")}

Confidence:
{item.get("confidence", 0)}

Source:
Document ID: {source.get("document_id")}
Title: {source.get("title")}
Authors: {json.dumps(source.get("authors", []), ensure_ascii=False)}
Year: {source.get("year")}
Page: {source.get("page_number")}
Chunk ID: {source.get("chunk_id")}

--------------------------------------------------
"""

        # -------------------------------------------------
        # Prompt
        # -------------------------------------------------

        prompt = f"""
You are an enterprise research evidence comparator.

Your task is to analyze ONLY the validated evidence
provided below.

Research Question:
{research_question}

VALIDATED EVIDENCE:

{evidence_context}

====================================================
IMPORTANT RULES
====================================================

1. Use ONLY the provided validated evidence.

2. Do not introduce outside knowledge.

3. Do not invent findings.

4. Do not treat the research question itself as evidence.

5. A single source can provide sufficient evidence for
   identifying a supported finding.

6. Multiple sources are NOT required to produce a
   comparison.

7. Do not mark evidence as insufficient merely because
   there is only one source.

8. "insufficient_evidence" should ONLY be used when
   there is genuinely no validated evidence relevant
   to the research question.

9. If some aspects of the research question are supported
   and others are not, use:

   "partially_supported"

10. If the available evidence directly addresses the
    research question sufficiently, use:

   "supported"

11. If evidence contradicts other evidence, describe the
    disagreement.

12. If evidence comes from only one perspective, this is
    NOT automatically a disagreement.

13. Do not manufacture agreements or disagreements.

14. Every finding must remain faithful to the evidence.

15. Do not add quantitative values that are not present
    in the evidence.

====================================================
COVERAGE
====================================================

Determine which aspects of the research question are
actually supported by the evidence.

For example, if the question asks:

"What AI technologies are being used and what are their
strengths and limitations?"

The evidence may support:

- AI / machine learning are being used
- AI can provide accurate and agile forecasting

But may NOT support:

- all AI technologies being used
- detailed limitations
- retail-specific implementation outcomes

In that case:

overall_position = "partially_supported"

====================================================
OUTPUT
====================================================

Return ONLY valid JSON.

Use exactly this structure:

{{
    "overall_position": "supported | partially_supported | insufficient_evidence",

    "coverage": {{
        "covered_aspects": [
            "Aspect directly supported by evidence"
        ],
        "missing_aspects": [
            "Aspect not supported by available evidence"
        ]
    }},

    "agreements": [
        {{
            "finding": "Finding supported by multiple evidence items",
            "evidence_indices": [0, 1]
        }}
    ],

    "disagreements": [
        {{
            "topic": "Topic where sources disagree",
            "positions": [
                {{
                    "position": "Position A",
                    "evidence_indices": [0]
                }},
                {{
                    "position": "Position B",
                    "evidence_indices": [1]
                }}
            ]
        }}
    ],

    "different_perspectives": [
        {{
            "perspective": "Distinct perspective supported by evidence",
            "evidence_indices": [0]
        }}
    ]
}}

If there is only one evidence item and it supports part
of the question:

overall_position should normally be:

"partially_supported"

unless the evidence sufficiently answers the question.

If there is no validated evidence:

overall_position should be:

"insufficient_evidence"
"""

        # -------------------------------------------------
        # LLM CALL
        # -------------------------------------------------

        response = self.llm_service.generate(prompt)

        parsed = self._parse_response(response)

        # -------------------------------------------------
        # Deterministic normalization
        # -------------------------------------------------

        return self._normalize(
            parsed,
            comparison_id,
            research_question,
            evidence
        )

    # =====================================================
    # PARSE
    # =====================================================

    def _parse_response(
        self,
        response
    ):

        if not isinstance(response, str):
            return {}

        try:
            parsed = json.loads(response)

        except json.JSONDecodeError:

            print(
                "EvidenceComparator: "
                "Failed to parse LLM response."
            )

            return {}

        if isinstance(parsed, dict):
            return parsed

        return {}

    # =====================================================
    # NORMALIZE
    # =====================================================

    def _normalize(
        self,
        parsed,
        comparison_id,
        research_question,
        evidence
    ):

        # -------------------------------------------------
        # If LLM failed but evidence exists
        # -------------------------------------------------

        if not parsed:

            return self._fallback_comparison(
                comparison_id,
                research_question,
                evidence
            )

        position = parsed.get(
            "overall_position",
            "partially_supported"
        )

        allowed_positions = {
            "supported",
            "partially_supported",
            "insufficient_evidence"
        }

        if position not in allowed_positions:

            position = (
                "partially_supported"
                if evidence
                else "insufficient_evidence"
            )

        # -------------------------------------------------
        # Safety rule:
        # Evidence exists → don't blindly accept
        # insufficient evidence.
        # -------------------------------------------------

        if evidence and position == "insufficient_evidence":

            position = "partially_supported"

        coverage = parsed.get(
            "coverage",
            {}
        )

        if not isinstance(coverage, dict):
            coverage = {}

        covered_aspects = coverage.get(
            "covered_aspects",
            []
        )

        missing_aspects = coverage.get(
            "missing_aspects",
            []
        )

        if not isinstance(
            covered_aspects,
            list
        ):
            covered_aspects = []

        if not isinstance(
            missing_aspects,
            list
        ):
            missing_aspects = []

        agreements = parsed.get(
            "agreements",
            []
        )

        if not isinstance(
            agreements,
            list
        ):
            agreements = []

        disagreements = parsed.get(
            "disagreements",
            []
        )

        if not isinstance(
            disagreements,
            list
        ):
            disagreements = []

        perspectives = parsed.get(
            "different_perspectives",
            []
        )

        if not isinstance(
            perspectives,
            list
        ):
            perspectives = []

        # -------------------------------------------------
        # Sources
        # -------------------------------------------------

        sources = self._build_sources(
            evidence
        )

        return {

            "comparison_id":
                comparison_id,

            "research_question":
                research_question,

            "comparison": {

                "overall_position":
                    position,

                "coverage": {

                    "covered_aspects":
                        covered_aspects,

                    "missing_aspects":
                        missing_aspects
                },

                "agreements":
                    agreements,

                "disagreements":
                    disagreements,

                "different_perspectives":
                    perspectives
            },

            "sources":
                sources
        }

    # =====================================================
    # FALLBACK COMPARISON
    # =====================================================

    def _fallback_comparison(
        self,
        comparison_id,
        research_question,
        evidence
    ):

        if not evidence:

            position = "insufficient_evidence"

            covered = []

            missing = [
                "No validated evidence was available."
            ]

        else:

            position = "partially_supported"

            covered = [
                item.get(
                    "claim",
                    ""
                )
                for item in evidence
                if item.get("claim")
            ]

            missing = [
                "Additional aspects of the research question "
                "are not supported by the available evidence."
            ]

        return {

            "comparison_id":
                comparison_id,

            "research_question":
                research_question,

            "comparison": {

                "overall_position":
                    position,

                "coverage": {

                    "covered_aspects":
                        covered,

                    "missing_aspects":
                        missing
                },

                "agreements": [],

                "disagreements": [],

                "different_perspectives": []
            },

            "sources":
                self._build_sources(evidence)
        }

    # =====================================================
    # SOURCE EXTRACTION
    # =====================================================

    def _build_sources(
        self,
        evidence
    ):

        sources = []

        seen = set()

        for item in evidence:

            source = item.get(
                "source",
                {}
            )

            document_id = source.get(
                "document_id"
            )

            chunk_id = source.get(
                "chunk_id"
            )

            key = (
                document_id,
                chunk_id
            )

            if key in seen:
                continue

            seen.add(key)

            sources.append({

                "document_id":
                    document_id,

                "title":
                    source.get(
                        "title"
                    ),

                "page_number":
                    source.get(
                        "page_number"
                    ),

                "chunk_id":
                    chunk_id,

                "source_url":
                    source.get(
                        "source_url"
                    )
            })

        return sources