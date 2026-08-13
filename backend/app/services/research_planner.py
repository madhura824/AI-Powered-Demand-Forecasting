import json

from app.services.llm_service import LLMService


class ResearchPlanner:

    def __init__(self):
        self.llm_service = LLMService()

    def create_research_plan(
        self,
        research_question: str
    ) -> dict:

        prompt = f"""
You are an enterprise research planning assistant.

Your task is to convert a user's research question
into a structured research plan.

User research question:
{research_question}

Create 4 to 5 focused research questions that together
provide comprehensive coverage of the original question.

The research questions should cover, where relevant:

1. Current applications or use cases
2. Technologies or approaches
3. Business impact or benefits
4. Challenges or limitations
5. Evidence or measurable outcomes

Return ONLY valid JSON in the following format:

{{
    "research_topic": "short description of the research topic",
    "research_questions": [
        "Research question 1",
        "Research question 2",
        "Research question 3",
        "Research question 4",
        "Research question 5"
    ]
}}

Do not include markdown.
Do not include explanations outside the JSON.
"""

        response = self.llm_service.generate(prompt)

        try:
            plan = json.loads(response)

        except json.JSONDecodeError:

            raise ValueError(
                "Research planner returned invalid JSON."
            )

        return plan