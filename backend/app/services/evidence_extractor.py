import json

from app.services.llm_service import LLMService


class EvidenceExtractor:

    def __init__(self):

        self.llm_service = LLMService()

    def extract(
        self,
        research_question: str,
        retrieval_results: dict
    ):

        extracted_evidence = []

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

        for index, document in enumerate(documents):

            metadata = metadatas[index]

            distance = distances[index]

            prompt = f"""
You are an enterprise research evidence extraction system.

Research Question:
{research_question}

Source Text:
{document}

Source Metadata:
{metadata}

Extract the important factual findings from the source text
that directly help answer the research question.

A source may contain multiple useful findings.

Return ONLY valid JSON.

Return an ARRAY of objects using this format:

[
    {{
        "claim": "A concise factual claim supported by the source.",
        "evidence": "The supporting information from the source.",
        "evidence_type": "research_finding",
        "confidence": 0.0
    }}
]

Rules:

1. Extract only information supported by the source.
2. Do not invent facts.
3. Do not infer information that is not present.
4. Extract multiple findings when appropriate.
5. Keep claims concise.
6. Confidence must be between 0 and 1.
7. If the source contains no useful evidence, return [].
"""

            response = self.llm_service.generate(prompt)

            print("\n========== LLM RESPONSE ==========")
            print(response)
            print("TYPE:", type(response))
            print("===================================\n")

            extracted = self._parse_response(response)

            for evidence in extracted:

                extracted_evidence.append({

                    "research_question":
                        research_question,

                    "claim":
                        evidence.get(
                            "claim",
                            ""
                        ),

                    "evidence":
                        evidence.get(
                            "evidence",
                            ""
                        ),

                    "evidence_type":
                        evidence.get(
                            "evidence_type",
                            "research_finding"
                        ),

                    "confidence":
                        evidence.get(
                            "confidence",
                            0.0
                        ),

                    "source": {

                        "document_id":
                            metadata.get(
                                "document_id"
                            ),

                        "title":
                            metadata.get(
                                "title"
                            ),

                        "authors":
                            metadata.get(
                                "authors"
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
                            metadata.get(
                                "chunk_id"
                            ),

                        "year":
                            metadata.get(
                                "year"
                            ),

                        "retrieval_distance":
                            distance
                    }
                })

        return extracted_evidence

    def _parse_response(
        self,
        response
    ):

        if not isinstance(response, str):

            return []

        try:

            parsed = json.loads(response)

        except json.JSONDecodeError:

            print(
                "Failed to parse LLM response as JSON."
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