from fastapi import FastAPI
from pydantic import BaseModel

from app.services.llm_service import LLMService
from app.services.retrieval_service import RetrievalService
from pydantic import BaseModel

from pydantic import BaseModel

from app.services.research_planner import ResearchPlanner
from app.services.research_retriever import ResearchRetriever

app = FastAPI(
    title="RetailInsight",
    description="Evidence-Based AI Research Agent",
    version="1.0.0"
)


class PromptRequest(BaseModel):
    prompt: str

class RetrievalRequest(BaseModel):
    query: list[str]
    n_results: int = 5

class ResearchRequest(BaseModel):
    question: str



@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "RetailInsight Research Agent"
    }


@app.post("/test/llm")
def test_llm(request: PromptRequest):

    llm_service = LLMService()

    response = llm_service.generate(
        request.prompt
    )

    return {
        "response": response
    }


@app.post("/research/plan")
def create_research_plan(
    request: ResearchRequest
):

    planner = ResearchPlanner()

    plan = planner.create_research_plan(
        request.question
    )

    return plan

@app.post("/research")
def conduct_research(
    request: ResearchRequest
):

    planner = ResearchPlanner()

    plan = planner.create_research_plan(
        request.question
    )

    retriever = ResearchRetriever()

    evidence = retriever.retrieve_for_research_questions(
        research_questions=plan["research_questions"],
        n_results=5
    )

    return {
        "research_topic": plan["research_topic"],
        "research_questions": plan["research_questions"],
        "evidence": evidence
    }