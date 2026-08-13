# import json
# import uuid

# from app.services.llm_service import LLMService


# class EvidenceComparator:

#     VALID_POSITIONS = {
#         "supported",
#         "partially_supported",
#         "contradicted",
#         "insufficient_evidence"
#     }

#     def __init__(self):
#         self.llm_service = LLMService()

#     # =====================================================
#     # COMPARE
#     # =====================================================

#     def compare(
#         self,
#         research_question: str,
#         evidence: list[dict]
#     ) -> dict:

#         if not evidence:
#             return self._empty_comparison(
#                 research_question
#             )

#         # -------------------------------------------------
#         # Build set of VALID source IDs
#         # -------------------------------------------------

#         valid_source_ids = {
#             item.get("source", {}).get("document_id")
#             for item in evidence
#             if item.get("source", {}).get("document_id")
#         }

#         if not valid_source_ids:
#             return self._empty_comparison(
#                 research_question
#             )

#         prompt = self._build_prompt(
#             research_question,
#             evidence,
#             valid_source_ids
#         )

#         response = self.llm_service.generate(prompt)

#         comparison = self._parse_response(response)

#         comparison = self._validate_comparison(
#             comparison,
#             valid_source_ids
#         )

#         return {
#             "comparison_id":
#                 str(uuid.uuid4()),

#             "research_question":
#                 research_question,

#             "comparison":
#                 comparison,

#             "sources":
#                 self._build_sources(evidence)
#         }

#     # =====================================================
#     # EMPTY COMPARISON
#     # =====================================================

#     def _empty_comparison(
#         self,
#         research_question: str
#     ) -> dict:

#         return {
#             "comparison_id":
#                 str(uuid.uuid4()),

#             "research_question":
#                 research_question,

#             "comparison": {
#                 "overall_position":
#                     "insufficient_evidence",

#                 "agreements": [],

#                 "disagreements": [],

#                 "different_perspectives": []
#             },

#             "sources": []
#         }

#     # =====================================================
#     # BUILD PROMPT
#     # =====================================================

#     def _build_prompt(
#         self,
#         research_question: str,
#         evidence: list[dict],
#         valid_source_ids: set
#     ) -> str:

#         evidence_text = []

#         for index, item in enumerate(
#             evidence,
#             start=1
#         ):

#             source = item["source"]

#             evidence_text.append(
#                 f"""
# EVIDENCE {index}

# Document ID:
# {source.get("document_id")}

# Title:
# {source.get("title")}

# Year:
# {source.get("year")}

# Page:
# {source.get("page_number")}

# Claim:
# {item.get("claim")}

# Evidence:
# {item.get("evidence")}

# Confidence:
# {item.get("confidence")}

# ----------------------------------------
# """
#             )

#         joined_evidence = "\n".join(
#             evidence_text
#         )

#         valid_ids_text = ", ".join(
#             sorted(valid_source_ids)
#         )

#         return f"""
# You are an evidence comparison engine
# for an enterprise research system.

# Research Question:
# {research_question}

# Validated Evidence:
# {joined_evidence}

# VALID SOURCE IDS:
# {valid_ids_text}

# Your task is to compare ONLY the validated evidence.
# STRICT RULES:

# 1. Use ONLY information present in the validated evidence.

# 2. Never introduce outside knowledge.

# 3. Never invent facts, statistics, claims, or sources.

# 4. You may ONLY use document IDs from VALID SOURCE IDS.

# 5. Every source_ids entry MUST contain an actual
#    document ID from VALID SOURCE IDS.

# 6. source_ids must be unique within each comparison item.

# 7. Do NOT treat absence of information as disagreement.

# 8. Do NOT call something a disagreement merely because
#    another source does not mention it.

# 9. Do NOT treat different confidence scores as disagreement.

# 10. A disagreement requires two sources making
#     materially conflicting claims about the same issue.

# 11. An agreement requires two or more sources providing
#     materially consistent evidence for the same conclusion.

# 12. A different perspective means sources address the
#     same research issue from genuinely different angles.
#     Mere omission is NOT a different perspective.

# 13. If there is not enough evidence to compare sources,
#     return insufficient_evidence.

# 14. Do not infer agreement from topic similarity.

# 15. Do not infer contradiction from different wording.

# 16. If only one source provides evidence, do not manufacture
#     agreements, disagreements, or different perspectives.

# 17. The overall position must be exactly one of:

#     supported
#     partially_supported
#     contradicted
#     insufficient_evidence

# 18. Use:

#     supported
#     when the available evidence clearly supports
#     the research question.

#     partially_supported
#     when the evidence supports only part of the question.

#     contradicted
#     only when reliable evidence directly conflicts.

#     insufficient_evidence
#     when the evidence is insufficient to reach a conclusion.

# Return ONLY valid JSON.

# Before determining overall_position:

# 1. Identify the major information requirements
#    contained in the research question.

# 2. Determine which requirements are directly
#    supported by the validated evidence.

# 3. Determine which requirements are unsupported.

# 4. Determine whether any requirements are directly
#    contradicted.

# 5. Use the following rule:

#    - All major requirements sufficiently supported
#      → supported

#    - Some major requirements supported but others
#      unsupported
#      → partially_supported

#    - No meaningful requirement supported
#      → insufficient_evidence

#    - Central claim directly contradicted
#      → contradicted
# ==================================================
# OVERALL POSITION
# ==================================================

# Determine how completely the validated evidence
# answers the research question.

# Use ONLY one of:

# - supported
# - partially_supported
# - contradicted
# - insufficient_evidence

# Definitions:

# SUPPORTED:
# Use ONLY when the evidence directly addresses
# the central question AND provides sufficient
# information to answer the major aspects of the
# question.

# PARTIALLY_SUPPORTED:
# Use when the evidence directly supports one or
# more important aspects of the question, but does
# not provide enough evidence to answer the complete
# question.

# CONTRADICTED:
# Use when one or more validated sources explicitly
# contradict the central claim or conclusion that
# would answer the research question.

# INSUFFICIENT_EVIDENCE:
# Use when there is no validated evidence that
# meaningfully addresses the research question.

# IMPORTANT:

# Do NOT mark a question as "supported" merely because
# the evidence is related to the research topic.

# The evidence must answer the research question itself.

# For multi-part questions, evaluate each major part
# independently.

# For example, if the question asks:

# "What technologies are used, and what are their
# strengths and limitations?"

# then evidence describing only one technology or
# only one limitation is NOT sufficient to mark the
# question as "supported".

# Use "partially_supported" instead.

# ==================================================
# AGREEMENTS
# ==================================================

# An agreement exists ONLY when two or more sources
# explicitly support the same or substantially
# equivalent factual finding.

# Do NOT create an agreement merely because sources
# discuss the same topic.

# ==================================================
# DISAGREEMENTS
# ==================================================

# A disagreement exists ONLY when two or more sources
# provide directly conflicting factual claims.

# IMPORTANT:

# - A source not mentioning something is NOT a disagreement.
# - Different confidence levels are NOT disagreements.
# - Different retrieval distances are NOT disagreements.
# - Different levels of detail are NOT disagreements.
# - Missing evidence is NOT a disagreement.

# ==================================================
# DIFFERENT PERSPECTIVES
# ==================================================

# Use this only when sources discuss the same research
# issue from genuinely different angles or emphasize
# different aspects without contradicting each other.

# Do NOT manufacture perspectives.

# ==================================================
# SOURCE IDS
# ==================================================

# Every source ID must come from the VALID SOURCE IDS list.

# Never invent a document ID.

# Never modify a document ID.

# Each source ID must be unique within one comparison item.

# ==================================================
# GENERAL RULES
# ==================================================

# - Use only the supplied evidence.
# - Do not use outside knowledge.
# - Do not invent statistics.
# - Do not infer unsupported facts.
# - Do not invent sources.
# - Do not treat missing information as disagreement.
# - Do not treat confidence differences as disagreement.
# - If there is insufficient evidence, say so.
# - Empty arrays are valid.
# - Be conservative.

# Return ONLY valid JSON.

# Expected format:

# {{
#     "overall_position": "supported",

#     "agreements": [
#         {{
#             "summary": "Two or more sources explicitly support the same finding.",
#             "source_ids": [
#                 "DOC-001",
#                 "DOC-002"
#             ]
#         }}
#     ],

#     "disagreements": [
#         {{
#             "summary": "Two sources explicitly make conflicting claims.",
#             "source_ids": [
#                 "DOC-001",
#                 "DOC-002"
#             ]
#         }}
#     ],

#     "different_perspectives": [
#         {{
#             "summary": "Sources emphasize different aspects without contradicting each other.",
#             "source_ids": [
#                 "DOC-001",
#                 "DOC-004"
#             ]
#         }}
#     ]
# }}
# """

#     # =====================================================
#     # PARSE
#     # =====================================================

#     def _parse_response(
#         self,
#         response: str
#     ) -> dict:

#         if not isinstance(response, str):
#             return self._default_comparison()

#         try:

#             parsed = json.loads(response)

#         except json.JSONDecodeError:

#             print(
#                 "EvidenceComparator: "
#                 "Failed to parse LLM response."
#             )

#             return self._default_comparison()

#         if not isinstance(parsed, dict):
#             return self._default_comparison()

#         return parsed

#     # =====================================================
#     # DEFAULT
#     # =====================================================

#     def _default_comparison(self):

#         return {
#             "overall_position":
#                 "insufficient_evidence",

#             "agreements": [],

#             "disagreements": [],

#             "different_perspectives": []
#         }

#     # =====================================================
#     # VALIDATE COMPARISON
#     # =====================================================

#     def _validate_comparison(
#         self,
#         comparison: dict,
#         valid_source_ids: set
#     ) -> dict:

#         # -------------------------------------------------
#         # Validate overall position
#         # -------------------------------------------------

#         overall_position = comparison.get(
#             "overall_position",
#             "insufficient_evidence"
#         )

#         if overall_position not in self.VALID_POSITIONS:

#             overall_position = (
#                 "insufficient_evidence"
#             )

#         # -------------------------------------------------
#         # Validate comparison groups
#         # -------------------------------------------------

#         agreements = self._validate_group(
#             comparison.get("agreements", []),
#             valid_source_ids
#         )

#         disagreements = self._validate_group(
#             comparison.get("disagreements", []),
#             valid_source_ids
#         )

#         different_perspectives = self._validate_group(
#             comparison.get("different_perspectives", []),
#             valid_source_ids
#         )

#         return {

#             "overall_position":
#                 overall_position,

#             "agreements":
#                 agreements,

#             "disagreements":
#                 disagreements,

#             "different_perspectives":
#                 different_perspectives
#         }

#     # =====================================================
#     # VALIDATE GROUP
#     # =====================================================

#     def _validate_group(
#         self,
#         items,
#         valid_source_ids: set
#     ) -> list:

#         if not isinstance(items, list):
#             return []

#         validated = []

#         for item in items:

#             if not isinstance(item, dict):
#                 continue

#             summary = item.get(
#                 "summary",
#                 ""
#             )

#             source_ids = item.get(
#                 "source_ids",
#                 []
#             )

#             if not isinstance(summary, str):
#                 continue

#             summary = summary.strip()

#             if not summary:
#                 continue

#             if not isinstance(source_ids, list):
#                 continue

#             # -------------------------------------------------
#             # Remove invalid IDs
#             # -------------------------------------------------

#             clean_source_ids = []

#             for source_id in source_ids:

#                 if not isinstance(
#                     source_id,
#                     str
#                 ):
#                     continue

#                 if source_id not in valid_source_ids:
#                     continue

#                 if source_id in clean_source_ids:
#                     continue

#                 clean_source_ids.append(
#                     source_id
#                 )

#             # -------------------------------------------------
#             # Comparison requires >= 2 sources
#             # -------------------------------------------------

#             if len(clean_source_ids) < 2:
#                 continue

#             validated.append({

#                 "summary":
#                     summary,

#                 "source_ids":
#                     clean_source_ids
#             })

#         return validated

#       def _empty_comparison(
#         self,
#         comparison_id,
#         research_question
#     ):

#         return {

#             "comparison_id":
#                 comparison_id,

#             "research_question":
#                 research_question,

#             "comparison": {

#                 "overall_position":
#                     "insufficient_evidence",

#                 "agreements": [],

#                 "disagreements": [],

#                 "different_perspectives": []
#             },

#             "sources": []
#         }
    
#     # =====================================================
#     # SOURCES
#     # =====================================================

#     def _build_sources(
#         self,
#         evidence: list[dict]
#     ) -> list[dict]:

#         sources = []

#         seen = set()

#         for item in evidence:

#             source = item.get(
#                 "source",
#                 {}
#             )

#             document_id = source.get(
#                 "document_id"
#             )

#             if not document_id:
#                 continue

#             # -------------------------------------------------
#             # Avoid duplicate source records
#             # -------------------------------------------------

#             source_key = (
#                 document_id,
#                 source.get("chunk_id")
#             )

#             if source_key in seen:
#                 continue

#             seen.add(source_key)

#             sources.append({

#                 "document_id":
#                     document_id,

#                 "title":
#                     source.get(
#                         "title"
#                     ),

#                 "page_number":
#                     source.get(
#                         "page_number"
#                     ),

#                 "chunk_id":
#                     source.get(
#                         "chunk_id"
#                     ),

#                 "source_url":
#                     source.get(
#                         "source_url"
#                     )
#             })

#         return sources



import json
import uuid

from app.services.llm_service import LLMService


class EvidenceComparator:

    VALID_POSITIONS = {
        "supported",
        "partially_supported",
        "contradicted",
        "insufficient_evidence"
    }

    def __init__(self):
        self.llm_service = LLMService()

    # =====================================================
    # COMPARE
    # =====================================================

    def compare(
    self,
    research_question: str,
    evidence: list[dict]
) -> dict:

        if not evidence:
            return self._empty_comparison(
                research_question
            )

        # -------------------------------------------------
        # Build set of VALID source IDs
        # -------------------------------------------------

        valid_source_ids = set()

        for item in evidence:

            source = item.get(
                "source",
                {}
            )

            document_id = source.get(
                "document_id"
            )

            if (
                isinstance(document_id, str)
                and document_id.strip()
            ):
                valid_source_ids.add(
                    document_id.strip()
                )

        if not valid_source_ids:
            return self._empty_comparison(
                research_question
            )

        prompt = self._build_prompt(
            research_question,
            evidence,
            valid_source_ids
        )

        response = self.llm_service.generate(
            prompt
        )

        comparison = self._parse_response(
            response
        )

        comparison = self._validate_comparison(
            comparison,
            valid_source_ids
        )

        return {
            "comparison_id":
                str(uuid.uuid4()),

            "research_question":
                research_question,

            "comparison":
                comparison,

            "sources":
                self._build_sources(evidence)
        }

    # =====================================================
    # EMPTY COMPARISON
    # =====================================================

    def _empty_comparison(
    self,
    research_question: str
) -> dict:

        return {
            "comparison_id":
                str(uuid.uuid4()),

            "research_question":
                research_question,

            "comparison":
                self._default_comparison(),

            "sources": []
        }

    def _validate_coverage(
    self,
    coverage
) -> dict:

        if not isinstance(
            coverage,
            dict
        ):
            return {
                "covered_aspects": [],
                "missing_aspects": []
            }

        covered = coverage.get(
            "covered_aspects",
            []
        )

        missing = coverage.get(
            "missing_aspects",
            []
        )

        if not isinstance(covered, list):
            covered = []

        if not isinstance(missing, list):
            missing = []

        covered = [
            item.strip()
            for item in covered
            if isinstance(item, str)
            and item.strip()
        ]

        missing = [
            item.strip()
            for item in missing
            if isinstance(item, str)
            and item.strip()    
        ]

        return {
            "covered_aspects": covered,
            "missing_aspects": missing
        }
    # =====================================================
    # BUILD PROMPT
    # =====================================================
    def _build_prompt(
    self,
    research_question: str,
    evidence: list[dict],
    valid_source_ids: set
) -> str:

            evidence_text = []

            for index, item in enumerate(
                evidence,
                start=1
            ):

                source = item.get("source", {})

                evidence_text.append(
                    f"""
        EVIDENCE {index}

        Document ID:
        {source.get("document_id")}

        Title:
        {source.get("title")}

        Year:
        {source.get("year")}

        Page:
        {source.get("page_number")}

        Claim:
        {item.get("claim")}

        Evidence:
        {item.get("evidence")}

        Confidence:
        {item.get("confidence")}

        ---
        """
                )

            joined_evidence = "\n".join(evidence_text)

            valid_ids_text = ", ".join(
                sorted(valid_source_ids)
            )

            return f"""
        You are an enterprise evidence comparison engine.

        Your task is to evaluate ONLY the validated evidence
        provided below against the research question.

        Research Question:
        {research_question}

        VALIDATED EVIDENCE:
        {joined_evidence}

        VALID SOURCE IDS:
        {valid_ids_text}

        =====================================================
        OVERALL POSITION
        =====================================================

        Use exactly ONE of:

        - supported
        - partially_supported
        - contradicted
        - insufficient_evidence

        Definitions:

        supported:
        The available evidence sufficiently answers the
        research question or its central proposition.

        partially_supported:
        The evidence directly supports one or more meaningful
        aspects of the research question, but important aspects
        remain unsupported or unanswered.

        contradicted:
        Reliable evidence directly conflicts with the central
        proposition being evaluated.

        insufficient_evidence:
        There is no meaningful validated evidence that allows
        the research question to be answered.

        IMPORTANT:

        Do NOT classify evidence as "supported" merely because
        at least one valid evidence item exists.

        Consider the scope of the research question.

        For example, if the question asks about:

        - technologies
        - advantages
        - limitations

        but the evidence only discusses technologies,
        the result should be:

        partially_supported

        not:

        supported.

        =====================================================
        COVERAGE
        =====================================================

        Identify:

        1. What meaningful aspects of the research question
        are actually supported by the evidence.

        2. What important aspects remain unsupported.

        Do not invent missing aspects beyond what is reasonably
        contained in the wording of the research question.

        =====================================================
        AGREEMENTS
        =====================================================

        An agreement exists ONLY when TWO OR MORE distinct
        source document IDs explicitly support the same or
        substantially equivalent factual finding.

        Do NOT create an agreement when:

        - only one source supports the finding
        - sources merely discuss the same topic
        - one source supports a broader concept
        - one source simply does not contradict another

        =====================================================
        DISAGREEMENTS
        =====================================================

        A disagreement exists ONLY when TWO OR MORE distinct
        sources explicitly make directly conflicting factual
        claims about the same issue.

        Do NOT classify the following as disagreements:

        - one source does not mention something
        - different confidence levels
        - different retrieval distances
        - different levels of detail
        - different terminology describing the same concept
        - one source contains more information than another
        - evidence gaps
        - missing evidence

        Never manufacture a disagreement.

        =====================================================
        DIFFERENT PERSPECTIVES
        =====================================================

        A different perspective exists only when TWO OR MORE
        sources explicitly address the same research issue from
        meaningfully different angles without contradicting each
        other.

        Do not manufacture perspectives merely because sources
        contain different information.

        =====================================================
        SOURCE RULES
        =====================================================

        Every source ID MUST come from:

        {valid_ids_text}

        Never:

        - invent a document ID
        - modify a document ID
        - use a source ID not provided above

        Each source_ids array MUST contain unique document IDs.

        =====================================================
        GENERAL RULES
        =====================================================

        - Use ONLY the supplied validated evidence.
        - Do not use outside knowledge.
        - Do not invent facts.
        - Do not invent statistics.
        - Do not infer unsupported claims.
        - Do not treat missing information as disagreement.
        - Do not treat confidence differences as disagreement.
        - Be conservative.
        - Empty arrays are valid.

        Return ONLY valid JSON.

        Expected format:

        {{
            "overall_position": "supported",

            "coverage": {{
                "covered_aspects": [
                    "Aspect directly supported by the evidence."
                ],

                "missing_aspects": [
                    "Important aspect not sufficiently supported."
                ]
            }},

            "agreements": [
                {{
                    "summary":
                        "Two or more sources explicitly support the same finding.",

                    "source_ids": [
                        "DOC-001",
                        "DOC-002"
                    ]
                }}
            ],

            "disagreements": [
                {{
                    "summary":
                        "Two sources explicitly make conflicting claims.",

                    "source_ids": [
                        "DOC-001",
                        "DOC-002"
                    ]
                }}
            ],

            "different_perspectives": [
                {{
                    "summary":
                        "Sources emphasize different aspects without contradicting each other.",

                    "source_ids": [
                        "DOC-001",
                        "DOC-004"
                    ]
                }}
            ]
        }}
        """
     # =====================================================
    # PARSE
    # =====================================================

    def _parse_response(
        self,
        response: str
    ) -> dict:

        if not isinstance(response, str):
            return self._default_comparison()

        try:

            parsed = json.loads(response)

        except json.JSONDecodeError:

            print(
                "EvidenceComparator: "
                "Failed to parse LLM response."
            )

            return self._default_comparison()

        if not isinstance(parsed, dict):
            return self._default_comparison()

        return parsed

    # =====================================================
    # DEFAULT
    # =====================================================
    def _default_comparison(self):

        return {
            "overall_position":
                "insufficient_evidence",

            "coverage": {
                "covered_aspects": [],
                "missing_aspects": []
            },

            "agreements": [],

            "disagreements": [],

            "different_perspectives": []
        }   
     # =====================================================
    # VALIDATE COMPARISON
    # =====================================================

    def _validate_comparison(
    self,
    comparison: dict,
    valid_source_ids: set
) -> dict:

        overall_position = comparison.get(
            "overall_position",
            "insufficient_evidence"
        )

        if overall_position not in self.VALID_POSITIONS:

            overall_position = (
                "insufficient_evidence"
            )

        coverage = self._validate_coverage(
            comparison.get(
                "coverage",
                {}
            )
        )

        agreements = self._validate_group(
            comparison.get(
                "agreements",
                []
            ),
            valid_source_ids
        )

        disagreements = self._validate_group(
            comparison.get(
                "disagreements",
                []
            ),
            valid_source_ids
        )

        different_perspectives = (
            self._validate_group(
                comparison.get(
                    "different_perspectives",
                    []
                ),
                valid_source_ids
            )
        )

        return {

            "overall_position":
                overall_position,

            "coverage":
                coverage,

            "agreements":
                agreements,

            "disagreements":
                disagreements,

            "different_perspectives":
                different_perspectives
        }
    # =====================================================
    # VALIDATE GROUP
    # =====================================================

    def _validate_group(
        self,
        items,
        valid_source_ids: set
    ) -> list:

        if not isinstance(items, list):
            return []

        validated = []

        for item in items:

            if not isinstance(item, dict):
                continue

            summary = item.get(
                "summary",
                ""
            )

            source_ids = item.get(
                "source_ids",
                []
            )

            if not isinstance(summary, str):
                continue

            summary = summary.strip()

            if not summary:
                continue

            if not isinstance(source_ids, list):
                continue

            # -------------------------------------------------
            # Remove invalid IDs
            # -------------------------------------------------

            clean_source_ids = []

            for source_id in source_ids:

                if not isinstance(
                    source_id,
                    str
                ):
                    continue

                if source_id not in valid_source_ids:
                    continue

                if source_id in clean_source_ids:
                    continue

                clean_source_ids.append(
                    source_id
                )

            # -------------------------------------------------
            # Comparison requires >= 2 sources
            # -------------------------------------------------

            if len(clean_source_ids) < 2:
                continue

            validated.append({

                "summary":
                    summary,

                "source_ids":
                    clean_source_ids
            })

        return validated

    # =====================================================
    # SOURCES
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

            # -------------------------------------------------
            # Avoid duplicate source records
            # -------------------------------------------------

            source_key = (
                document_id,
                source.get("chunk_id")
            )

            if source_key in seen:
                continue

            seen.add(source_key)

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
                    source.get(
                        "chunk_id"
                    ),

                "source_url":
                    source.get(
                        "source_url"
                    )
            })

        return sources