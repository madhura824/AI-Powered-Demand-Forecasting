from fastapi import FastAPI
from pydantic import BaseModel

from app.services.llm_service import LLMService
from app.services.retrieval_service import RetrievalService

app = FastAPI(
    title="RetailInsight",
    description="Evidence-Based AI Research Agent",
    version="1.0.0"
)


class PromptRequest(BaseModel):
    prompt: str

class RetrievalRequest(BaseModel):
    query: str
    n_results: int = 5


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

@app.post("/test/retrieval")
def test_retrieval(request: RetrievalRequest):

    retrieval_service = RetrievalService()

    results = retrieval_service.retrieve(
        query=request.query,
        n_results=request.n_results
    )

    return results