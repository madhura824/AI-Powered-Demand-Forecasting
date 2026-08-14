import json
import uuid

from app.services.llm_service import LLMService


class ResearchReportGenerator:

    VALID_POSITIONS = {
        "supported",
        "partially_supported",
        "contradicted",
        "insufficient_evidence"
    }

    def __init__(self):
        self.llm_service = LLMService()

    # =====================================================
    # GENERATE REPORT
    # =====================================================

    def generate(
        self,
        research_topic: str,
        research_questions: list[str],
        validated_evidence: list[dict],
        comparisons: list[dict],
        syntheses: list[dict]
    ) -> dict:

        report_id = str(uuid.uuid4())

        sections = []

        for research_question in research_questions:

            question_evidence = [
                item
                for item in validated_evidence
                if item.get("research_question")
                == research_question
            ]

            question_comparison = self._find_comparison(
                research_question,
                comparisons
            )

            question_synthesis = self._find_synthesis(
                research_question,
                syntheses
            )

            section = self._build_section(
                research_question=research_question,
                evidence=question_evidence,
                comparison=question_comparison,
                synthesis=question_synthesis
            )

            sections.append(section)

        executive_summary = self._generate_executive_summary(
            research_topic=research_topic,
            sections=sections
        )

        overall_conclusion = self._generate_overall_conclusion(
            research_topic=research_topic,
            sections=sections
        )

        limitations = self._build_limitations(
            sections
        )

        sources = self._build_sources(
            validated_evidence
        )

        return {
            "report_id": report_id,

            "research_topic":
                research_topic,

            "executive_summary":
                executive_summary,

            "sections":
                sections,

            "overall_conclusion":
                overall_conclusion,

            "limitations":
                limitations,

            "sources":
                sources
        }

    # =====================================================
    # FIND COMPARISON
    # =====================================================

    def _find_comparison(
        self,
        research_question: str,
        comparisons: list[dict]
    ) -> dict:

        for comparison in comparisons:

            if (
                comparison.get("research_question")
                == research_question
            ):
                return comparison

        return {
            "comparison": {
                "overall_position":
                    "insufficient_evidence",

                "coverage": {
                    "covered_aspects": [],
                    "missing_aspects": []
                },

                "agreements": [],
                "disagreements": [],
                "different_perspectives": []
            },

            "sources": []
        }

    # =====================================================
    # FIND SYNTHESIS
    # =====================================================

    def _find_synthesis(
        self,
        research_question: str,
        syntheses: list[dict]
    ) -> dict | None:

        for synthesis in syntheses:

            if (
                synthesis.get("research_question")
                == research_question
            ):
                return synthesis

        return None

    # =====================================================
    # BUILD SECTION
    # =====================================================

    def _build_section(
        self,
        research_question: str,
        evidence: list[dict],
        comparison: dict,
        synthesis: dict | None
    ) -> dict:

        # -------------------------------------------------
        # Determine position
        # -------------------------------------------------

        if synthesis:

            overall_position = synthesis.get(
                "overall_position",
                "insufficient_evidence"
            )

            confidence = self._safe_confidence(
                synthesis.get("confidence", 0)
            )

            answer = synthesis.get(
                "answer",
                ""
            )

            key_findings = synthesis.get(
                "key_findings",
                []
            )

            evidence_gaps = synthesis.get(
                "evidence_gaps",
                []
            )

        else:

            overall_position = (
                "insufficient_evidence"
            )

            confidence = 0

            answer = (
                "Insufficient evidence is available "
                "to answer this research question."
            )

            key_findings = []

            evidence_gaps = []

        # -------------------------------------------------
        # Safety normalization
        # -------------------------------------------------

        if overall_position not in self.VALID_POSITIONS:

            overall_position = (
                "insufficient_evidence"
            )

        # -------------------------------------------------
        # If no evidence exists, force insufficient
        # -------------------------------------------------

        if not evidence:

            overall_position = (
                "insufficient_evidence"
            )

            confidence = 0

            if not answer:
                answer = (
                    "Insufficient evidence is available "
                    "to answer this research question."
                )

            key_findings = []

        # -------------------------------------------------
        # Comparison data
        # -------------------------------------------------

        comparison_data = comparison.get(
            "comparison",
            {}
        )

        # -------------------------------------------------
        # Sources
        # -------------------------------------------------

        sources = self._build_question_sources(
            evidence
        )

        # -------------------------------------------------
        # Final section
        # -------------------------------------------------

        return {

            "research_question":
                research_question,

            "answer":
                answer,

            "overall_position":
                overall_position,

            "confidence":
                confidence,

            "key_findings":
                key_findings,

            "evidence_gaps":
                evidence_gaps,

            "comparison": {

                "agreements":
                    comparison_data.get(
                        "agreements",
                        []
                    ),

                "disagreements":
                    comparison_data.get(
                        "disagreements",
                        []
                    ),

                "different_perspectives":
                    comparison_data.get(
                        "different_perspectives",
                        []
                    )
            },

            "sources":
                sources
        }

    # =====================================================
    # QUESTION SOURCES
    # =====================================================

    def _build_question_sources(
        self,
        evidence: list[dict]
    ) -> list[dict]:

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

            if not document_id:
                continue

            if document_id in seen:
                continue

            seen.add(document_id)

            sources.append({

                "document_id":
                    document_id,

                "title":
                    source.get(
                        "title"
                    ),

                "authors":
                    source.get(
                        "authors",
                        []
                    ),

                "year":
                    source.get(
                        "year"
                    ),

                "source_url":
                    source.get(
                        "source_url"
                    )
            })

        return sources

    # =====================================================
    # EXECUTIVE SUMMARY
    # =====================================================

    def _generate_executive_summary(
        self,
        research_topic: str,
        sections: list[dict]
    ) -> str:

        summary_context = []

        for section in sections:

            summary_context.append({

                "research_question":
                    section[
                        "research_question"
                    ],

                "answer":
                    section[
                        "answer"
                    ],

                "overall_position":
                    section[
                        "overall_position"
                    ],

                "confidence":
                    section[
                        "confidence"
                    ],

                "key_findings":
                    section[
                        "key_findings"
                    ],

                "evidence_gaps":
                    section[
                        "evidence_gaps"
                    ]
            })

        prompt = f"""
You are an enterprise research report writer.

Research Topic:
{research_topic}

Research Findings:
{json.dumps(
    summary_context,
    ensure_ascii=False,
    indent=2
)}

Write a concise executive summary.

STRICT RULES:

1. Use ONLY the supplied research findings.
2. Do not introduce outside knowledge.
3. Do not invent statistics.
4. Do not invent sources.
5. Do not strengthen claims.
6. Clearly distinguish supported findings from evidence gaps.
7. If evidence is insufficient, explicitly state that.
8. Do not claim that something was proven if the
   overall_position is partially_supported.
9. Do not hide important evidence gaps.
10. Keep the summary concise and factual.

Return ONLY the executive summary text.
"""

        response = self.llm_service.generate(
            prompt
        )

        if not isinstance(response, str):
            return self._default_executive_summary(
                research_topic,
                sections
            )

        response = response.strip()

        if not response:
            return self._default_executive_summary(
                research_topic,
                sections
            )

        return response

    # =====================================================
    # DEFAULT EXECUTIVE SUMMARY
    # =====================================================

    def _default_executive_summary(
        self,
        research_topic: str,
        sections: list[dict]
    ) -> str:

        supported = sum(
            1
            for section in sections
            if section[
                "overall_position"
            ] == "supported"
        )

        partial = sum(
            1
            for section in sections
            if section[
                "overall_position"
            ] == "partially_supported"
        )

        insufficient = sum(
            1
            for section in sections
            if section[
                "overall_position"
            ] == "insufficient_evidence"
        )

        return (
            f"The research examined {research_topic}. "
            f"{supported} research question(s) were supported, "
            f"{partial} were partially supported, and "
            f"{insufficient} had insufficient evidence."
        )

    # =====================================================
    # OVERALL CONCLUSION
    # =====================================================

    def _generate_overall_conclusion(
        self,
        research_topic: str,
        sections: list[dict]
    ) -> str:

        context = []

        for section in sections:

            context.append({

                "research_question":
                    section[
                        "research_question"
                    ],

                "answer":
                    section[
                        "answer"
                    ],

                "overall_position":
                    section[
                        "overall_position"
                    ],

                "key_findings":
                    section[
                        "key_findings"
                    ],

                "evidence_gaps":
                    section[
                        "evidence_gaps"
                    ]
            })

        prompt = f"""
You are an enterprise research conclusion writer.

Research Topic:
{research_topic}

Research Sections:
{json.dumps(
    context,
    ensure_ascii=False,
    indent=2
)}

Write an overall conclusion.

STRICT RULES:

- Use ONLY the supplied research sections.
- Do not introduce outside knowledge.
- Do not invent facts.
- Do not invent statistics.
- Do not make unsupported recommendations.
- Respect each section's overall_position.
- Mention major evidence gaps.
- If the evidence is insufficient, explicitly say so.
- Do not turn partial evidence into a definitive conclusion.

Return ONLY the conclusion text.
"""

        response = self.llm_service.generate(
            prompt
        )

        if not isinstance(response, str):
            return self._default_conclusion(
                research_topic,
                sections
            )

        response = response.strip()

        if not response:
            return self._default_conclusion(
                research_topic,
                sections
            )

        return response

    # =====================================================
    # DEFAULT CONCLUSION
    # =====================================================

    def _default_conclusion(
        self,
        research_topic: str,
        sections: list[dict]
    ) -> str:

        insufficient = [
            section
            for section in sections
            if section[
                "overall_position"
            ] == "insufficient_evidence"
        ]

        partial = [
            section
            for section in sections
            if section[
                "overall_position"
            ] == "partially_supported"
        ]

        supported = [
            section
            for section in sections
            if section[
                "overall_position"
            ] == "supported"
        ]

        parts = [
            f"Based on the available evidence for {research_topic}, "
            "the findings should be interpreted according to "
            "the evidence available for each research question."
        ]

        if supported:
            parts.append(
                f"{len(supported)} research question(s) "
                "have sufficient supporting evidence."
            )

        if partial:
            parts.append(
                f"{len(partial)} research question(s) "
                "are only partially supported."
            )

        if insufficient:
            parts.append(
                f"{len(insufficient)} research question(s) "
                "have insufficient evidence for a definitive answer."
            )

        return " ".join(parts)

    # =====================================================
    # LIMITATIONS
    # =====================================================

    def _build_limitations(
        self,
        sections: list[dict]
    ) -> list[str]:

        limitations = []

        seen = set()

        for section in sections:

            for gap in section.get(
                "evidence_gaps",
                []
            ):

                if not isinstance(
                    gap,
                    str
                ):
                    continue

                gap = gap.strip()

                if not gap:
                    continue

                normalized = gap.lower()

                if normalized in seen:
                    continue

                seen.add(normalized)

                limitations.append(
                    gap
                )

        return limitations

    # =====================================================
    # GLOBAL SOURCES
    # =====================================================

    def _build_sources(
        self,
        evidence: list[dict]
    ) -> list[dict]:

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

            if not document_id:
                continue

            if document_id in seen:
                continue

            seen.add(document_id)

            sources.append({

                "document_id":
                    document_id,

                "title":
                    source.get(
                        "title"
                    ),

                "authors":
                    source.get(
                        "authors",
                        []
                    ),

                "year":
                    source.get(
                        "year"
                    ),

                "source_url":
                    source.get(
                        "source_url"
                    )
            })

        return sources

    # =====================================================
    # CONFIDENCE
    # =====================================================

    def _safe_confidence(
        self,
        value
    ) -> float:

        try:

            confidence = float(
                value
            )

        except (
            TypeError,
            ValueError
        ):

            return 0.0

        return max(
            0.0,
            min(
                confidence,
                1.0
            )
        )