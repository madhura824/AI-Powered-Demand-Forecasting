# RetailInsight — Evidence-Based AI Research Agent

RetailInsight is an **Evidence-Based AI Research Agent** designed to answer research questions using a structured, traceable, and evidence-driven workflow.

The system takes a high-level research question from the user, decomposes it into focused research questions, retrieves relevant information from a reusable knowledge base, extracts and validates evidence, compares findings, generates conclusions, and produces a final research report with **source traceability**.

The current implementation is intentionally designed as an **MVP**, focusing on the core research pipeline rather than large-scale production infrastructure.

---

# 1. Project Objective

The objective of RetailInsight is to demonstrate how an AI-powered research system can move beyond simple LLM-generated answers by introducing:

* Research question decomposition
* Knowledge-base retrieval
* Evidence extraction
* Evidence validation
* Evidence classification
* Evidence comparison
* Contradiction/disagreement detection
* Evidence-backed synthesis
* Source traceability
* Reusable knowledge storage

The system is particularly focused on:

> **AI Transformation in Retail Demand Forecasting**

For example, a user may ask:

```text
How is AI transforming retail demand forecasting?
```

Instead of sending this question directly to an LLM and accepting its response, RetailInsight processes the request through multiple research stages.

---

# 2. Core Features

The current MVP covers the following core capabilities:

| Feature                              | Status |
| ------------------------------------ | ------ |
| Research question                    | ✅      |
| Question decomposition               | ✅      |
| Evidence retrieval                   | ✅      |
| Finding extraction                   | ✅      |
| Evidence classification              | ✅      |
| Evidence validation                  | ✅      |
| Evidence comparison                  | ✅      |
| Contradiction/disagreement detection | ✅      |
| Conclusion generation                | ✅      |
| Source traceability                  | ✅      |
| Reusable knowledge base              | ✅      |

The most important design principle is:

> **Conclusions should be grounded in retrieved and validated evidence rather than being generated purely from the LLM's general knowledge.**

---

# 3. High-Level Architecture

The backend follows a service-oriented architecture where each major research responsibility is handled by a dedicated service.

```text
                    ┌──────────────────────┐
                    │       User           │
                    │ Research Question    │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     FastAPI API       │
                    │      /research        │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   Research Planner   │
                    │                      │
                    │ Question             │
                    │ Decomposition        │
                    └──────────┬───────────┘
                               │
                               ▼
                  ┌───────────────────────────┐
                  │     Research Retriever    │
                  │                           │
                  │ Query → ChromaDB          │
                  └────────────┬──────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   Evidence Processor │
                    │                      │
                    │ Extract              │
                    │ Classify             │
                    │ Validate             │
                    │ Normalize            │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  Evidence Comparator │
                    │                      │
                    │ Agreements           │
                    │ Disagreements        │
                    │ Perspectives         │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Research Synthesizer │
                    │                      │
                    │ Evidence → Answer    │
                    └──────────┬───────────┘
                               │
                               ▼
                  ┌────────────────────────┐
                  │ Research Report        │
                  │ Generator              │
                  └────────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │    Final Response    │
                    │                      │
                    │ Findings             │
                    │ Evidence             │
                    │ Sources              │
                    │ Traceability         │
                    └──────────────────────┘
```

---

# 4. End-to-End Research Workflow

The primary endpoint is:

```http
POST /research
```

The complete workflow is:

```text
User Question
      ↓
Research Planning
      ↓
Question Decomposition
      ↓
Knowledge Base Retrieval
      ↓
Evidence Processing
      ↓
Evidence Validation
      ↓
Evidence Comparison
      ↓
Research Synthesis
      ↓
Report Generation
      ↓
Final Research Report
```

Each stage has a specific responsibility.

---

# 5. Stage 1 — Research Planning

The first stage is handled by:

```text
ResearchPlanner
```

The user provides a broad research question.

Example:

```text
How is AI transforming retail demand forecasting?
```

The planner converts this broad question into:

1. A research topic
2. Multiple focused research questions

Example output:

```json
{
  "research_topic": "AI's impact on retail demand forecasting",
  "research_questions": [
    "What are the current applications and use cases of AI in retail demand forecasting, and how do they compare to traditional methods?",
    "What AI technologies and approaches are being used in retail demand forecasting, and what are their respective strengths and limitations?",
    "What are the business benefits and measurable outcomes of implementing AI in retail demand forecasting, and what are the key challenges and limitations to adoption?"
  ]
}
```

This allows the system to investigate different dimensions of the original question independently.

---

# 6. Stage 2 — Evidence Retrieval

The next stage is handled by:

```text
ResearchRetriever
```

The retriever receives the generated research questions and searches the reusable knowledge base.

The current implementation uses:

```text
ChromaDB
+
Sentence Transformers
+
all-MiniLM-L6-v2
```

The retrieval flow is:

```text
Research Question
       ↓
Embedding
       ↓
ChromaDB Similarity Search
       ↓
Relevant Document Chunks
```

The current `/research` endpoint retrieves:

```python
n_results=5
```

for each research question.

The retrieval results contain information such as:

* Document ID
* Chunk ID
* Retrieved text
* Metadata
* Source information
* Retrieval distance

Example:

```text
DOC-004-chunk-3
```

---

# 7. Reusable Knowledge Base

The knowledge base is stored using:

```text
ChromaDB PersistentClient
```

The default persistence directory is:

```text
./chroma_db
```

The collection is:

```text
retail_research
```

The embedding model is:

```text
all-MiniLM-L6-v2
```

The embedding function is explicitly configured for the collection.

The system therefore does not need to query an external web search engine for every research request.

Instead:

```text
Documents
   ↓
PDF/Text Extraction
   ↓
Chunking
   ↓
Embeddings
   ↓
ChromaDB
```

Once ingested, the documents become reusable across future research requests.

---

# 8. Knowledge Base Ingestion

Knowledge-base ingestion is handled through:

```text
scripts/ingest_knowledge_base.py
```

The ingestion script reads metadata from:

```text
data/metadata.json
```

and documents from:

```text
data/documents/
```

The general ingestion flow is:

```text
PDF
 ↓
Text Extraction
 ↓
Chunking
 ↓
Metadata Combination
 ↓
Embedding
 ↓
ChromaDB
```

Chunks are assigned IDs such as:

```text
DOC-004-chunk-3
DOC-004-chunk-28
DOC-004-chunk-73
```

This chunk-level identification is important for traceability.

---

# 9. Stage 3 — Evidence Processing

After retrieval, the retrieved chunks are passed to:

```text
EvidenceProcessor
```

The EvidenceProcessor is one of the most important components in the system.

It acts as the central evidence-processing layer.

It is responsible for:

* Finding extraction
* Evidence classification
* Evidence validation
* Evidence normalization
* Claim/evidence alignment
* Quantitative claim validation
* Source verification

The project intentionally combines these responsibilities into a single:

```text
EvidenceProcessor
```

rather than maintaining separate:

```text
EvidenceValidator
EvidenceNormalizer
```

components.

---

# 10. Evidence Extraction

The LLM receives the research question and retrieved material and identifies useful evidence.

The processor attempts to produce structured information such as:

```json
{
  "research_question": "...",
  "claim": "...",
  "evidence": "...",
  "evidence_type": "research_finding",
  "confidence": 0.95,
  "source": {
    "document_id": "DOC-004",
    "title": "...",
    "page_number": 1,
    "chunk_id": "DOC-004-chunk-3"
  }
}
```

The important distinction is:

```text
Claim
```

versus

```text
Evidence
```

The claim represents what the system believes the source supports.

The evidence represents the actual supporting statement retrieved from the source.

---

# 11. Evidence Classification

Evidence is classified into meaningful categories.

For example:

```text
research_finding
```

The classification allows downstream components to understand what type of information is being used.

This is preferable to treating every retrieved text chunk as equally useful evidence.

---

# 12. Evidence Validation

Evidence validation is one of the key features of RetailInsight.

The system does not blindly trust the LLM-generated claim.

The EvidenceProcessor performs multiple checks.

Important validation methods include:

```python
_is_reference_only()
```

Checks whether the extracted evidence is merely referring to another source rather than providing actual supporting information.

---

```python
_evidence_exists_in_source()
```

Checks whether the extracted evidence actually exists within the retrieved source content.

---

```python
_claim_evidence_aligned()
```

Checks whether the claim and evidence are sufficiently aligned.

The current implementation uses a lexical overlap threshold:

```text
0.65
```

This helps prevent situations where the LLM produces a claim that is only loosely related to the retrieved text.

---

```python
_quantitative_claim_supported()
```

Provides additional validation when a claim contains quantitative information.

This is important because numerical claims require stronger grounding than generic statements.

---

# 13. Evidence Validation Result

Validated evidence contains a validation object.

Example:

```json
{
  "supported": true,
  "reason": "The quoted evidence directly supports the claim."
}
```

This makes the reasoning process more transparent.

Instead of simply returning:

```text
AI forecasting is better.
```

the system can show:

```text
Claim
↓
Evidence
↓
Validation
↓
Source
```

This is the foundation of the project's traceability feature.

---

# 14. LLM Integration

The system uses:

```text
Groq
```

through the application's:

```text
LLMService
```

The architecture separates the application logic from the actual LLM provider.

The flow is:

```text
Application Service
       ↓
LLMService
       ↓
Groq Client
       ↓
Groq API
```

The project uses a dedicated infrastructure layer:

```text
app/infrastructure/llm/groq/
```

This makes the LLM provider replaceable without rewriting the research pipeline.

---

# 15. Groq Rate-Limit Consideration

During development, the project encountered Groq TPM rate limits.

For example:

```text
Rate limit reached for model llama-3.1-8b-instant
TPM Limit: 6000
```

The original implementation used:

```python
ThreadPoolExecutor(max_workers=3)
```

for evidence processing.

However, three simultaneous LLM calls can consume the shared token-per-minute quota very quickly.

Therefore, the current `/research` implementation intentionally processes evidence sequentially:

```python
for item in retrieved_evidence:

    result = processor.process(
        research_question=item["research_question"],
        retrieval_results=item["results"]
    )
```

This reduces the likelihood of exhausting the Groq TPM limit.

---

# 16. Stage 4 — Evidence Comparison

After evidence processing, the system groups evidence according to research question.

The comparison is handled by:

```text
EvidenceComparator
```

For every research question, the comparator analyzes the available validated evidence.

The comparison structure can identify:

```text
Agreements
Disagreements
Different perspectives
Coverage
Missing aspects
Overall position
```

For example:

```json
{
  "overall_position": "supported",
  "coverage": {
    "covered_aspects": [
      "AI-based forecasting is accurate",
      "AI-based forecasting is dynamic"
    ],
    "missing_aspects": []
  },
  "agreements": [
    {
      "finding": "AI-based forecasting is accurate and dynamic",
      "evidence_indices": [0, 1]
    }
  ],
  "disagreements": [],
  "different_perspectives": []
}
```

---

# 17. Contradiction Detection

Contradictions are handled as part of the evidence comparison stage.

Rather than assuming that all sources agree, the comparator can identify:

```text
Agreement
Disagreement
Different Perspective
```

This is important for evidence-based research because different sources may produce different conclusions.

The system therefore has the foundation for handling conflicting research findings.

---

# 18. Evidence Coverage

The comparator also determines whether sufficient evidence exists to answer a research question.

For example:

```json
{
  "overall_position": "insufficient_evidence",
  "coverage": {
    "covered_aspects": [],
    "missing_aspects": [
      "No validated evidence was available."
    ]
  }
}
```

This prevents the system from inventing an answer when evidence is missing.

---

# 19. Stage 5 — Research Synthesis

After comparison, the system generates a synthesis for each research question.

This stage is handled by:

```text
ResearchSynthesizer
```

The synthesizer receives:

```text
Research Topic
+
Research Question
+
Validated Evidence
+
Evidence Comparison
```

and produces:

```text
Answer
Key Findings
Evidence Gaps
Overall Position
Confidence
Source IDs
```

Example:

```json
{
  "research_question": "...",
  "answer": "AI-based forecasting is accurate and dynamic...",
  "key_findings": [
    {
      "finding": "AI-based forecasting is accurate and dynamic",
      "source_ids": ["DOC-004"],
      "confidence": 0.95
    }
  ],
  "evidence_gaps": [],
  "overall_position": "supported",
  "confidence": 0.95,
  "source_ids": [
    "DOC-004",
    "DOC-002"
  ]
}
```

---

# 20. Handling Insufficient Evidence

An important behavior of the system is that it can explicitly report insufficient evidence.

For example:

```json
{
  "answer": "Insufficient evidence is available to answer this research question.",
  "overall_position": "insufficient_evidence",
  "confidence": 0
}
```

This is intentional.

The system should prefer:

```text
Insufficient evidence
```

over:

```text
Unsupported AI-generated conclusions
```

This is an important characteristic of an evidence-based research agent.

---

# 21. Stage 6 — Report Generation

The final research report is generated using:

```text
ResearchReportGenerator
```

The report receives:

```text
Research Topic
Research Questions
Syntheses
Comparisons
Validated Evidence
```

The resulting report contains:

* Report ID
* Research topic
* Executive summary
* Research sections
* Answers
* Key findings
* Evidence gaps
* Comparisons
* Sources
* Overall conclusion
* Limitations

---

# 22. Final Report Structure

A simplified report structure looks like:

```text
Research Report
│
├── Executive Summary
│
├── Research Question 1
│   ├── Answer
│   ├── Key Findings
│   ├── Evidence Gaps
│   ├── Comparison
│   └── Sources
│
├── Research Question 2
│   ├── Answer
│   ├── Key Findings
│   ├── Evidence Gaps
│   ├── Comparison
│   └── Sources
│
├── Research Question 3
│   ├── Answer
│   ├── Key Findings
│   ├── Evidence Gaps
│   ├── Comparison
│   └── Sources
│
├── Overall Conclusion
│
├── Limitations
│
└── Sources
```

---

# 23. Source Traceability

Traceability is one of the most important features of RetailInsight.

Every validated finding can be traced back through:

```text
Conclusion
   ↓
Key Finding
   ↓
Evidence
   ↓
Document
   ↓
Page
   ↓
Chunk
   ↓
Source URL
```

For example:

```text
Finding:
AI-based forecasting is accurate and dynamic

        ↓

Source:
DOC-004

        ↓

Document:
Machine Learning and Deep Learning Models
for Demand Forecasting in Supply Chain Management

        ↓

Page:
1

        ↓

Chunk:
DOC-004-chunk-3

        ↓

Source:
MDPI publication
```

This makes the research output auditable.

---

# 24. Why Traceability Matters

Traditional LLM applications generally produce:

```text
Question
   ↓
LLM
   ↓
Answer
```

RetailInsight instead follows:

```text
Question
   ↓
Research Plan
   ↓
Retrieved Sources
   ↓
Evidence
   ↓
Validation
   ↓
Comparison
   ↓
Synthesis
   ↓
Conclusion
```

Therefore, the user can understand:

> **Why did the system reach this conclusion?**

rather than simply receiving an answer.

This is especially important for enterprise research and decision-support applications.

---

# 25. FastAPI Endpoints

The backend currently exposes the following endpoints.

---

## GET `/health`

Used to verify that the backend is running.

Example:

```http
GET /health
```

Response:

```json
{
  "status": "healthy",
  "service": "RetailInsight Research Agent"
}
```

---

## POST `/test/llm`

Used to test the Groq LLM integration independently.

Request:

```json
{
  "prompt": "Explain demand forecasting."
}
```

Response:

```json
{
  "response": "..."
}
```

---

## POST `/research/plan`

Runs only the research planning stage.

Request:

```json
{
  "question": "How is AI transforming retail demand forecasting?"
}
```

Returns:

```text
Research Topic
+
Research Questions
```

This endpoint is useful for testing question decomposition independently.

---

## POST `/research/extract-evidence`

Runs:

```text
Planning
↓
Retrieval
↓
Evidence Extraction
```

It is primarily useful for development and testing individual pipeline stages.

---

## POST `/research`

This is the primary production-facing MVP endpoint.

It runs the complete research workflow:

```text
PLAN
 ↓
RETRIEVE
 ↓
PROCESS EVIDENCE
 ↓
COMPARE
 ↓
SYNTHESIZE
 ↓
GENERATE REPORT
```

Request:

```json
{
  "question": "How is AI transforming retail demand forecasting?"
}
```

---

# 26. `/research` Endpoint Flow

The current implementation follows this sequence.

### Step 1 — Planning

```python
planner = ResearchPlanner()

plan = planner.create_research_plan(
    request.question
)
```

---

### Step 2 — Retrieval

```python
retriever = ResearchRetriever()

retrieved_evidence = (
    retriever.retrieve_for_research_questions(
        research_questions=research_questions,
        n_results=5
    )
)
```

The retrieval count is deliberately kept relatively small because retrieved text is later sent to the LLM.

---

### Step 3 — Evidence Processing

```python
processor = EvidenceProcessor()

processed_evidence = []

for item in retrieved_evidence:

    result = processor.process(
        research_question=item["research_question"],
        retrieval_results=item["results"]
    )

    if result:
        processed_evidence.extend(result)
```

Evidence processing is currently sequential to reduce Groq token-per-minute pressure.

---

### Step 4 — Comparison

Evidence is grouped by research question.

```python
question_evidence = [
    item
    for item in processed_evidence
    if item.get("research_question") == question
]
```

The comparator then evaluates that evidence.

---

### Step 5 — Synthesis

The synthesizer receives the question-specific evidence and its comparison.

```python
synthesis = synthesizer.synthesize(
    research_topic=research_topic,
    research_question=question,
    evidence=question_evidence,
    comparison=question_comparison
)
```

---

### Step 6 — Report

The final report is generated from the completed research artifacts.

```python
report = report_generator.generate(
    research_topic=research_topic,
    research_questions=research_questions,
    syntheses=syntheses,
    comparisons=comparisons,
    validated_evidence=processed_evidence
)
```

---

# 27. Current Backend Directory Structure

The backend follows a layered structure similar to:

```text
BackEnd/
│
├── app/
│   │
│   ├── main.py
│   │
│   ├── services/
│   │   │
│   │   ├── llm_service.py
│   │   ├── research_planner.py
│   │   ├── research_retriever.py
│   │   ├── evidence_extractor.py
│   │   ├── evidence_processor.py
│   │   ├── evidence_comparator.py
│   │   ├── research_synthesizer.py
│   │   └── research_report_generator.py
│   │
│   └── infrastructure/
│       │
│       └── llm/
│           │
│           └── groq/
│               └── groq_client.py
│
├── data/
│   ├── documents/
│   └── metadata.json
│
├── scripts/
│   └── ingest_knowledge_base.py
│
├── chroma_db/
│
├── .env
├── requirements.txt
└── README.md
```

---

# 28. Responsibilities of Major Components

| Component                  | Responsibility                                                    |
| -------------------------- | ----------------------------------------------------------------- |
| `main.py`                  | API endpoints and pipeline orchestration                          |
| `ResearchPlanner`          | Research question decomposition                                   |
| `ResearchRetriever`        | Retrieves relevant evidence                                       |
| `ChromaClient`             | Vector database interaction                                       |
| `EvidenceExtractor`        | Extracts candidate evidence                                       |
| `EvidenceProcessor`        | Evidence extraction, classification, validation and normalization |
| `EvidenceComparator`       | Compares findings and detects disagreements                       |
| `ResearchSynthesizer`      | Generates evidence-backed answers                                 |
| `ResearchReportGenerator`  | Creates final research report                                     |
| `LLMService`               | Application-level LLM abstraction                                 |
| `GroqClient`               | Groq API communication                                            |
| `ingest_knowledge_base.py` | Knowledge-base ingestion                                          |

---

# 29. Technology Stack

### Backend

```text
Python
FastAPI
Pydantic
```

### AI / LLM

```text
Groq API
LLMService
```

### Vector Database

```text
ChromaDB
```

### Embeddings

```text
Sentence Transformers
all-MiniLM-L6-v2
```

### Document Processing

```text
PDF text extraction
Document chunking
Metadata processing
```

### Concurrency

The original evidence-processing implementation used:

```text
ThreadPoolExecutor
```

but the current implementation intentionally processes LLM calls sequentially because of Groq TPM constraints.

---

# 30. Data Flow

The complete data flow can be summarized as:

```text
User Question
      │
      ▼
ResearchPlanner
      │
      ├── Research Topic
      │
      └── Research Questions
                  │
                  ▼
          ResearchRetriever
                  │
                  ▼
              ChromaDB
                  │
                  ▼
          Retrieved Chunks
                  │
                  ▼
         EvidenceProcessor
                  │
          ┌───────┴────────┐
          │                │
       Claims           Evidence
          │                │
          └───────┬────────┘
                  │
                  ▼
             Validation
                  │
                  ▼
          Validated Evidence
                  │
                  ▼
        EvidenceComparator
                  │
                  ▼
             Comparison
                  │
                  ▼
        ResearchSynthesizer
                  │
                  ▼
              Synthesis
                  │
                  ▼
       ResearchReportGenerator
                  │
                  ▼
            Final Report
```

---

# 31. Example Research Result

For the research question:

```text
What are the business benefits and measurable outcomes
of implementing AI in retail demand forecasting?
```

The system may identify evidence such as:

```text
Claim:
AI-based forecasting is far more accurate than traditional methods.

Evidence:
AI-based forecasting is far more accurate than conventional methods...

Source:
DOC-004

Page:
1

Chunk:
DOC-004-chunk-3

Confidence:
0.95
```

Another source may provide:

```text
Claim:
Machine learning models can be used to predict retail demand accurately.

Source:
DOC-002

Page:
1

Chunk:
DOC-002-chunk-1

Confidence:
0.95
```

The comparator can then establish:

```text
Overall Position:
supported
```

and the synthesizer can produce an evidence-backed conclusion.

---

# 32. Evidence Confidence

Evidence contains a confidence score.

Example:

```json
{
  "confidence": 0.95
}
```

The confidence represents the system's assessment of how strongly the extracted finding is supported by the retrieved material.

It should not be interpreted as a statistical probability of truth.

Instead, it is an internal evidence-support confidence score.

---

# 33. Evidence Gaps

The system explicitly tracks missing evidence.

Example:

```json
{
  "evidence_gaps": [
    "No validated evidence was available for this research question."
  ]
}
```

This allows the final report to distinguish between:

```text
Supported conclusion
```

and:

```text
Insufficient evidence
```

This behavior is important for preventing overconfident research output.

---

# 34. Current MVP Scope

RetailInsight is intentionally kept as a focused MVP.

The system currently prioritizes:

```text
Research Quality
+
Evidence Grounding
+
Traceability
+
Explainability
```

rather than implementing a large number of production features.

The current MVP does not attempt to solve:

* Distributed task queues
* Large-scale document crawling
* Multi-user authentication
* Persistent research history
* Complex workflow orchestration
* Real-time collaborative research
* Enterprise observability
* Large-scale distributed vector databases

These can be introduced later if the application needs to scale.

---

# 35. Design Principles

The backend follows several important principles.

### Evidence First

The LLM should reason over retrieved evidence instead of generating unsupported information.

### Traceability

Every important finding should be traceable to a source.

### Explicit Uncertainty

When evidence is insufficient, the system should say so.

### Separation of Responsibilities

Each research stage is represented by a dedicated service.

### Replaceable LLM Layer

LLM access is abstracted through:

```text
LLMService
```

and:

```text
GroqClient
```

making future model/provider changes easier.

### Reusable Knowledge

Documents are embedded and stored once in the knowledge base and can be reused across research requests.

---

# 36. Running the Backend

Create and activate the virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables in:

```text
.env
```

For example:

```env
GROQ_API_KEY=your_api_key
```

Run the FastAPI application:

```bash
uvicorn app.main:app --reload
```

The API will be available locally at:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

---

# 37. Knowledge Base Ingestion

Before running research, documents should be ingested into ChromaDB.

Run:

```bash
python scripts/ingest_knowledge_base.py
```

The process:

```text
data/documents/
      ↓
Document extraction
      ↓
Chunking
      ↓
Embeddings
      ↓
ChromaDB
```

Once ingestion is completed, the resulting vector database is stored in:

```text
chroma_db/
```

---

# 38. Testing the API

Health check:

```http
GET /health
```

Test LLM:

```http
POST /test/llm
```

Research planning:

```http
POST /research/plan
```

Evidence extraction:

```http
POST /research/extract-evidence
```

Complete research:

```http
POST /research
```

The complete pipeline should primarily be tested through:

```http
POST /research
```

---

# 39. Frontend Integration

The frontend communicates primarily with:

```http
POST /research
```

The recommended frontend flow is:

```text
ResearchInput
      ↓
ResearchProgress
      ↓
ResearchSummary
      ↓
ResearchQuestion
      ↓
EvidenceCard
      ↓
SourceCard
      ↓
TraceabilityPanel
```

The frontend should primarily display the **final structured result**, while `ResearchProgress` communicates the stages being executed.

The internal intermediate LLM prompts and raw retrieval data do not need to be exposed directly to the user.

The important user-visible pipeline is:

```text
Planning
   ↓
Retrieving Evidence
   ↓
Validating Findings
   ↓
Comparing Evidence
   ↓
Generating Conclusions
   ↓
Research Complete
```

---

# 40. Frontend Traceability Experience

The most important frontend interaction is the ability to move from:

```text
Research Question
       ↓
Finding
       ↓
Evidence
       ↓
Source
```

For example:

```text
Finding

AI-based forecasting is accurate and dynamic.

        ↓
View Evidence

"AI-based forecasting strategies are dynamic..."

        ↓
Source

Machine Learning and Deep Learning Models
for Demand Forecasting in Supply Chain Management

        ↓
Page 1
        ↓
DOC-004-chunk-3
        ↓
Source URL
```

This demonstrates the core value of the application.

---

# 41. Current Backend Response

The `/research` endpoint returns:

```json
{
  "research_topic": "...",
  "research_questions": [],
  "validated_evidence": [],
  "comparisons": [],
  "syntheses": [],
  "report": {}
}
```

This structure intentionally exposes the major research artifacts so that the frontend can present the research process and final result separately.

---

# 42. Future Improvements

Potential future improvements include:

### Retrieval

* Hybrid search
* Metadata filtering
* Better reranking
* Larger knowledge bases

### Evidence Validation

* Semantic similarity validation
* More sophisticated claim verification
* Numerical consistency checks
* Citation quality scoring

### Research

* Web search integration
* Additional document formats
* Automatic source discovery
* Multi-hop research

### Performance

* Background task processing
* LLM request batching
* Caching
* Rate-limit aware retry logic

### Production

* Authentication
* User research history
* Persistent report storage
* Observability
* Logging
* Metrics
* Distributed deployment

---

# 43. MVP Architecture Summary

RetailInsight can be summarized as:

```text
                    USER
                      │
                      ▼
             ┌─────────────────┐
             │ FastAPI Backend │
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │ ResearchPlanner │
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │    Retriever    │
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │    ChromaDB     │
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │EvidenceProcessor│
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │EvidenceComparator│
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │ ResearchSynthesizer │
             └────────┬────────┘
                      │
                      ▼
             ┌─────────────────┐
             │ Report Generator│
             └────────┬────────┘
                      │
                      ▼
                FINAL REPORT
                      │
             ┌────────┴────────┐
             ▼                 ▼
          FINDINGS          SOURCES
             │                 │
             └────────┬────────┘
                      ▼
                TRACEABILITY
```

---

# 44. Final Takeaway

RetailInsight is not simply an LLM chatbot.

Its primary architectural value is the **evidence-driven research pipeline**:

```text
Question
   ↓
Decompose
   ↓
Retrieve
   ↓
Extract
   ↓
Validate
   ↓
Compare
   ↓
Synthesize
   ↓
Report
   ↓
Trace Back to Source
```

The key differentiator of the MVP is therefore:

> **An evidence-grounded AI research workflow where generated findings and conclusions can be traced back to the underlying source documents.**

This provides a stronger foundation for enterprise research applications than a direct question-to-LLM architecture.
