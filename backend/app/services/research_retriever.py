from app.services.retrieval_service import RetrievalService


class ResearchRetriever:

    def __init__(self):

        self.retrieval_service = RetrievalService()

    def retrieve_for_research_questions(
        self,
        research_questions: list[str],
        n_results: int = 3
    ) -> list[dict]:

        research_results = []

        for question in research_questions:

            results = self.retrieval_service.retrieve(
                query=question,
                n_results=n_results
            )

            research_results.append({
                "research_question": question,
                "results": results
            })

        return research_results