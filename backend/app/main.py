from fastapi import FastAPI
from pydantic import BaseModel
from concurrent.futures import ThreadPoolExecutor


from app.services.evidence_processor import EvidenceProcessor
from app.services.llm_service import LLMService
from app.services.research_planner import ResearchPlanner
from app.services.research_retriever import ResearchRetriever
from app.services.evidence_extractor import EvidenceExtractor
from app.services.evidence_comparator import EvidenceComparator


app = FastAPI(
    title="RetailInsight",
    description="Evidence-Based AI Research Agent",
    version="1.0.0"
)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class PromptRequest(BaseModel):
    prompt: str


class RetrievalRequest(BaseModel):
    query: list[str]
    n_results: int = 5


class ResearchRequest(BaseModel):
    question: str


# --------------------------------------------------
# HEALTH
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "RetailInsight Research Agent"
    }


# --------------------------------------------------
# TEST LLM
# --------------------------------------------------

@app.post("/test/llm")
def test_llm(request: PromptRequest):

    llm_service = LLMService()

    response = llm_service.generate(
        request.prompt
    )

    return {
        "response": response
    }


# --------------------------------------------------
# RESEARCH PLAN
# --------------------------------------------------

@app.post("/research/plan")
def create_research_plan(
    request: ResearchRequest
):

    planner = ResearchPlanner()

    plan = planner.create_research_plan(
        request.question
    )

    return plan


# --------------------------------------------------
# EXTRACT EVIDENCE
# --------------------------------------------------

@app.post("/research/extract-evidence")
def extract_evidence(
    request: ResearchRequest
):

    planner = ResearchPlanner()

    plan = planner.create_research_plan(
        request.question
    )

    retriever = ResearchRetriever()

    evidence = retriever.retrieve_for_research_questions(
        research_questions=plan["research_questions"],
        n_results=3
    )

    extractor = EvidenceExtractor()

    extracted_evidence = []

    for item in evidence:

        results = extractor.extract(
        research_question=item["research_question"],
        retrieval_results=item["results"]
        )

    extracted_evidence.extend(results)

    extracted_evidence.append({

            "research_question":
                item["research_question"],

            "evidence":
                results
        })

    return {

        "research_topic":
            plan["research_topic"],

        "research_questions":
            plan["research_questions"],

        "evidence":
            extracted_evidence
    }




# --------------------------------------------------
# MAIN RESEARCH
# --------------------------------------------------

@app.post("/research")
def conduct_research(
    request: ResearchRequest
):

    # =================================================
    # 1. PLAN
    # =================================================

    planner = ResearchPlanner()

    plan = planner.create_research_plan(
        request.question
    )

    # =================================================
    # 2. RETRIEVE
    # =================================================

    retriever = ResearchRetriever()

    evidence = retriever.retrieve_for_research_questions(
        research_questions=plan["research_questions"],
        n_results=3
    )

    # =================================================
    # 3. PROCESS EVIDENCE
    #    Extract + Validate + Normalize
    # =================================================

    processor = EvidenceProcessor()

    def process_question(item):

        return processor.process(
            research_question=item[
                "research_question"
            ],
            retrieval_results=item[
                "results"
            ]
        )

    # Process questions concurrently
    with ThreadPoolExecutor(
        max_workers=3
    ) as executor:

        results = list(
            executor.map(
                process_question,
                evidence
            )
        )

    processed_evidence = []

    for result in results:
        processed_evidence.extend(result)

    # =================================================
    # 4. COMPARE
    # =================================================

    comparator = EvidenceComparator()

    comparisons = []

    for question in plan[
        "research_questions"
    ]:

        question_evidence = [
            item
            for item in processed_evidence
            if item[
                "research_question"
            ] == question
        ]

        comparison = comparator.compare(
            research_question=question,
            evidence=question_evidence
        )

        comparisons.append(
            comparison
        )

    # =================================================
    # 5. RESPONSE
    # =================================================

    return {

        "research_topic":
            plan["research_topic"],

        "research_questions":
            plan["research_questions"],

        "validated_evidence":
            processed_evidence,

        "comparisons":
            comparisons
    }