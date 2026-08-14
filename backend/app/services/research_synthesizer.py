import json
import uuid

from app.services.llm_service import LLMService


class ResearchSynthesizer:

    def __init__(self):
        self.llm_service = LLMService()

    # =====================================================
    # SYNTHESIZE
    # =====================================================

    def synthesize(
        self,
        research_topic: str,
        research_question: str,
        evidence: list[dict],
        comparison: dict
    ) -> dict:

        synthesis_id = str(
            uuid.uuid4()
        )

        # -------------------------------------------------
        # No evidence
        # -------------------------------------------------

        if not evidence:

            return {

                "synthesis_id":
                    synthesis_id,

                "research_topic":
                    research_topic,

                "research_question":
                    research_question,

                "answer":
                    "Insufficient evidence is available "
                    "to answer this research question.",

                "key_findings": [],

                "evidence_gaps": [
                    "No validated evidence was available "
                    "for this research question."
                ],

                "overall_position":
                    "insufficient_evidence",

                "confidence":
                    0,

                "source_ids": []
            }

        # -------------------------------------------------
        # Evidence context
        # -------------------------------------------------

        evidence_context = ""

        for index, item in enumerate(evidence):

            source = item.get(
                "source",
                {}
            )

            evidence_context += f"""
EVIDENCE {index}

Claim:
{item.get("claim", "")}

Exact Evidence:
{item.get("evidence", "")}

Confidence:
{item.get("confidence", 0)}

Document ID:
{source.get("document_id")}

Title:
{source.get("title")}

Year:
{source.get("year")}

Page:
{source.get("page_number")}

--------------------------------------------------
"""

        # -------------------------------------------------
        # Comparison context
        # -------------------------------------------------

        comparison_context = json.dumps(
            comparison.get(
                "comparison",
                {}
            ),
            ensure_ascii=False,
            indent=2
        )

        # -------------------------------------------------
        # Prompt
        # -------------------------------------------------

        prompt = f"""
You are an enterprise research synthesis engine.

Your job is to synthesize ONLY the validated evidence
provided below.

Research Topic:
{research_topic}

Research Question:
{research_question}

VALIDATED EVIDENCE:

{evidence_context}

COMPARISON:

{comparison_context}

====================================================
STRICT RULES
====================================================

1. Use ONLY the validated evidence.

2. Do NOT use outside knowledge.

3. Do NOT infer facts that are not explicitly supported.

4. Do NOT introduce new technologies, benefits,
   limitations, percentages, metrics, or outcomes.

5. Do NOT convert "significantly impacts" into
   "improves accuracy" unless the evidence explicitly
   states improved accuracy.

6. Do NOT convert supply-chain evidence into
   retail-specific evidence unless the source explicitly
   discusses retail.

7. Every key finding MUST correspond directly to a
   validated evidence claim.

8. The answer MUST NOT be stronger than the evidence.

9. If the evidence answers only part of the question,
   return "partially_supported".

10. If there is evidence but important aspects of the
    question remain unanswered, explicitly list those
    aspects in evidence_gaps.

11. If evidence is completely absent, return
    "insufficient_evidence".

12. Confidence must reflect the available evidence,
    not how confident the model is in its own answer.

13. source_ids must contain ONLY document IDs appearing
    in the validated evidence.

====================================================
POSITION RULES
====================================================

Use:

supported
    when the evidence sufficiently answers the question.

partially_supported
    when some aspects are supported but other aspects
    remain unsupported.

insufficient_evidence
    only when no validated evidence is available.

====================================================
OUTPUT
====================================================

Return ONLY valid JSON.

Use:

{{
    "answer": "Evidence-grounded answer to the question.",

    "key_findings": [
        {{
            "finding": "Finding directly supported by evidence.",
            "source_ids": ["DOC-001"],
            "confidence": 0.90
        }}
    ],

    "evidence_gaps": [
        "Specific aspect not supported by the evidence."
    ],

    "overall_position":
        "supported | partially_supported | insufficient_evidence",

    "confidence": 0.0,

    "source_ids": [
        "DOC-001"
    ]
}}
"""

        # -------------------------------------------------
        # LLM CALL
        # -------------------------------------------------

        response = self.llm_service.generate(
            prompt
        )

        parsed = self._parse_response(
            response
        )

        return self._normalize(
            parsed,
            synthesis_id,
            research_topic,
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

        if not isinstance(
            response,
            str
        ):
            return {}

        try:

            parsed = json.loads(
                response
            )

        except json.JSONDecodeError:

            print(
                "ResearchSynthesizer: "
                "Failed to parse LLM response."
            )

            return {}

        if isinstance(
            parsed,
            dict
        ):
            return parsed

        return {}

    # =====================================================
    # NORMALIZE
    # =====================================================

    def _normalize(
        self,
        parsed,
        synthesis_id,
        research_topic,
        research_question,
        evidence
    ):

        document_ids = list({
            item.get(
                "source",
                {}
            ).get(
                "document_id"
            )
            for item in evidence
            if item.get(
                "source",
                {}
            ).get(
                "document_id"
            )
        })

        # -------------------------------------------------
        # Fallback
        # -------------------------------------------------

        if not parsed:

            findings = []

            for item in evidence:

                findings.append({

                    "finding":
                        item.get(
                            "claim",
                            ""
                        ),

                    "source_ids": [
                        item.get(
                            "source",
                            {}
                        ).get(
                            "document_id"
                        )
                    ],

                    "confidence":
                        item.get(
                            "confidence",
                            0
                        )
                })

            return {

                "synthesis_id":
                    synthesis_id,

                "research_topic":
                    research_topic,

                "research_question":
                    research_question,

                "answer":
                    "The available evidence partially "
                    "addresses this research question.",

                "key_findings":
                    findings,

                "evidence_gaps": [
                    "Additional evidence is required "
                    "to fully answer the research question."
                ],

                "overall_position":
                    "partially_supported",

                "confidence":
                    self._calculate_confidence(
                        evidence
                    ),

                "source_ids":
                    document_ids
            }

        # -------------------------------------------------
        # Position
        # -------------------------------------------------

        position = parsed.get(
            "overall_position",
            "partially_supported"
        )

        allowed = {
            "supported",
            "partially_supported",
            "insufficient_evidence"
        }

        if position not in allowed:

            position = (
                "partially_supported"
                if evidence
                else "insufficient_evidence"
            )

        # Evidence exists → don't blindly allow
        # insufficient evidence.

        if evidence and position == "insufficient_evidence":

            position = "partially_supported"

        # -------------------------------------------------
        # Answer
        # -------------------------------------------------

        answer = str(
            parsed.get(
                "answer",
                ""
            )
        ).strip()

        if not answer:

            answer = (
                "The available evidence partially "
                "addresses this research question."
            )

        # -------------------------------------------------
        # Findings
        # -------------------------------------------------

        key_findings = parsed.get(
            "key_findings",
            []
        )

        if not isinstance(
            key_findings,
            list
        ):
            key_findings = []

        # -------------------------------------------------
        # Evidence gaps
        # -------------------------------------------------

        evidence_gaps = parsed.get(
            "evidence_gaps",
            []
        )

        if not isinstance(
            evidence_gaps,
            list
        ):
            evidence_gaps = []

        # -------------------------------------------------
        # Confidence
        # -------------------------------------------------

        try:

            confidence = float(
                parsed.get(
                    "confidence",
                    self._calculate_confidence(
                        evidence
                    )
                )
            )

        except (
            TypeError,
            ValueError
        ):

            confidence = self._calculate_confidence(
                evidence
            )

        confidence = max(
            0,
            min(
                confidence,
                1
            )
        )

        # -------------------------------------------------
        # Sources
        # -------------------------------------------------

        parsed_source_ids = parsed.get(
            "source_ids",
            []
        )

        if not isinstance(
            parsed_source_ids,
            list
        ):
            parsed_source_ids = []

        source_ids = [
            source_id
            for source_id in parsed_source_ids
            if source_id in document_ids
        ]

        # If LLM omitted sources, use actual evidence.

        if not source_ids:

            source_ids = document_ids

        # -------------------------------------------------
        # Return
        # -------------------------------------------------

        return {

            "synthesis_id":
                synthesis_id,

            "research_topic":
                research_topic,

            "research_question":
                research_question,

            "answer":
                answer,

            "key_findings":
                key_findings,

            "evidence_gaps":
                evidence_gaps,

            "overall_position":
                position,

            "confidence":
                confidence,

            "source_ids":
                source_ids
        }

    # =====================================================
    # CONFIDENCE
    # =====================================================

    def _calculate_confidence(
        self,
        evidence
    ):

        if not evidence:
            return 0

        values = []

        for item in evidence:

            try:

                values.append(
                    float(
                        item.get(
                            "confidence",
                            0
                        )
                    )
                )

            except (
                TypeError,
                ValueError
            ):
                pass

        if not values:
            return 0

        return round(
            sum(values) / len(values),
            2
        )