from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.services.evidence_processor import EvidenceProcessor
from app.services.llm_service import LLMService
from app.services.research_planner import ResearchPlanner
from app.services.research_retriever import ResearchRetriever
from app.services.evidence_extractor import EvidenceExtractor
from app.services.evidence_comparator import EvidenceComparator
from app.services.research_synthesizer import ResearchSynthesizer

from app.services.research_report_generator import ResearchReportGenerator

app = FastAPI(
    title="RetailInsight",
    description="Evidence-Based AI Research Agent",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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

    research_topic = plan[
        "research_topic"
    ]

    research_questions = plan[
        "research_questions"
    ]

    # =================================================
    # 2. RETRIEVE
    # =================================================

    retriever = ResearchRetriever()

    retrieved_evidence = (
        retriever.retrieve_for_research_questions(
            research_questions=research_questions,

            # Keep retrieval smaller because the
            # evidence processor sends the retrieved
            # text to the LLM.
            n_results=3
        )
    )

    # =================================================
    # 3. PROCESS EVIDENCE
    # =================================================

    processor = EvidenceProcessor()

    processed_evidence = []

    # IMPORTANT:
    # Do NOT process these concurrently.
    #
    # Groq TPM is shared across requests.
    # Concurrent LLM calls can exhaust the TPM
    # limit very quickly.

    for item in retrieved_evidence:

        result = processor.process(

            research_question=item[
                "research_question"
            ],

            retrieval_results=item[
                "results"
            ]

        )

        if result:

            processed_evidence.extend(
                result
            )

    # =================================================
    # 4. COMPARE
    # =================================================

    comparator = EvidenceComparator()

    comparisons = []

    for question in research_questions:

        question_evidence = [

            item

            for item in processed_evidence

            if item.get(
                "research_question"
            ) == question

        ]

        comparison = comparator.compare(

            research_question=question,

            evidence=question_evidence

        )

        comparisons.append(
            comparison
        )

    # =================================================
    # 5. SYNTHESIZE
    # =================================================

    synthesizer = ResearchSynthesizer()

    syntheses = []

    for question in research_questions:

        question_evidence = [

            item

            for item in processed_evidence

            if item.get(
                "research_question"
            ) == question

        ]

        question_comparison = next(

            (
                item

                for item in comparisons

                if item.get(
                    "research_question"
                ) == question

            ),

            None

        )

        synthesis = synthesizer.synthesize(

            research_topic=research_topic,

            research_question=question,

            evidence=question_evidence,

            comparison=question_comparison

        )

        syntheses.append(
            synthesis
        )

    # =================================================
    # 6. REPORT
    # =================================================

    report_generator = ResearchReportGenerator()

    report = report_generator.generate(

        research_topic=research_topic,

        research_questions=research_questions,

        syntheses=syntheses,

        comparisons=comparisons,
        validated_evidence=processed_evidence


    )

    # =================================================
    # 7. RESPONSE
    # =================================================

    return {

        "research_topic":
            research_topic,

        "research_questions":
            research_questions,

        "validated_evidence":
            processed_evidence,

        "comparisons":
            comparisons,

        "syntheses":
            syntheses,

        "report":
            report

    }