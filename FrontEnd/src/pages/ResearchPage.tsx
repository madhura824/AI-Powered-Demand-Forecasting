import { useMemo, useState } from "react";
import FinalReport from "../components/FinalReport";
import ResearchInput from "../components/ResearchInput";
import ResearchProgress from "../components/ResearchProgress";
import ResearchSummary from "../components/ResearchSummary";
import ResearchQuestion from "../components/ResearchQuestion";
import EvidenceCard from "../components/EvidenceCard";
import SourceCard from "../components/SourceCard";
import TraceabilityPanel from "../components/TraceabilityPanel";
import ComparisonCard from "../components/ComparisonCard";
import { conductResearch } from "../services/researchApi";

import type {
    ResearchResponse,
    ResearchStage,
    ResearchQuestionData,
    ValidatedEvidence,
} from "../definitions";

import "../styles/ResearchPage.css"


const ResearchPage = () => {


    const [research, setResearch] =
        useState<ResearchResponse | null>(null);


    const [isLoading, setIsLoading] = useState(false);

    const [currentStage, setCurrentStage] =
        useState<ResearchStage>("planning");

    const [error, setError] =
        useState<string | null>(null);


    const [selectedQuestion, setSelectedQuestion] =
        useState<string | null>(null);
    //get evidence for seleced question
    const [selectedEvidence, setSelectedEvidence] =
        useState<ValidatedEvidence | null>(null);



    const questionEvidence = useMemo(() => {
        if (!research || !selectedQuestion) {
            return [];
        }

        return research.validated_evidence.filter(
            (item) =>
                item.research_question === selectedQuestion
        );
    }, [research, selectedQuestion]);

    //get synthesis for seleced question
    const selectedSynthesis = useMemo(() => {
        if (!research || !selectedQuestion) {
            return null;
        }

        return (
            research.syntheses.find(
                (item) =>
                    item.research_question ===
                    selectedQuestion
            ) ?? null
        );
    }, [research, selectedQuestion]);

    // get comparison for selected question
    const selectedComparison = useMemo(() => {
        if (!research || !selectedQuestion) {
            return null;
        }

        return (
            research.comparisons.find(
                (item) =>
                    item.research_question === selectedQuestion
            ) ?? null
        );
    }, [research, selectedQuestion]);

    // start research

    const simulateProgress = () => {
        setCurrentStage("planning");

        const timers = [
            window.setTimeout(() => {
                setCurrentStage("retrieving");
            }, 1500),

            window.setTimeout(() => {
                setCurrentStage("processing");
            }, 4000),

            window.setTimeout(() => {
                setCurrentStage("comparing");
            }, 8000),

            window.setTimeout(() => {
                setCurrentStage("synthesizing");
            }, 12000),
        ];

        return () => {
            timers.forEach((timer) => {
                window.clearTimeout(timer);
            });
        };
    };

    const handleResearch = async (question: string) => {
        const trimmedQuestion = question.trim();

        if (!trimmedQuestion) {
            return;
        }

        setIsLoading(true);
        setError(null);
        setResearch(null);
        setSelectedQuestion(null);
        setSelectedEvidence(null);

        // Start pipeline
        setCurrentStage("planning");

        const cleanupProgress =
            simulateProgress();

        try {

            const result = await conductResearch(
                trimmedQuestion
            );


            cleanupProgress();


            setCurrentStage("completed");


            setResearch(result);

            if (result.research_questions?.length) {
                setSelectedQuestion(
                    result.research_questions[0]
                );
            }

        } catch (err) {
            cleanupProgress();

            console.error(
                "Research failed:",
                err
            );

            setError(
                err instanceof Error
                    ? err.message
                    : "Something went wrong while conducting research."
            );

        } finally {
            setIsLoading(false);
        }
    };
    //handle question selection

    const handleQuestionSelect = (
        researchQuestion: string
    ) => {
        setSelectedQuestion(researchQuestion);

        // Reset evidence selection
        setSelectedEvidence(null);
    };

    //handle evidence selection

    const handleEvidenceSelect = (
        evidence: ValidatedEvidence
    ) => {
        setSelectedEvidence(evidence);
    };

    //autoselect first evidence
    const activeEvidence =
        selectedEvidence &&
            questionEvidence.includes(selectedEvidence)
            ? selectedEvidence
            : questionEvidence[0] ?? null;



    return (
        <main className="research-page">

            {/* rsearch inpuut*/}

            <ResearchInput
                onSubmit={handleResearch}
                loading={isLoading}
            />

            {/* error*/}

            {error && (
                <div className="research-error">
                    <strong>Research failed</strong>

                    <p>{error}</p>
                </div>
            )}

            {/* progress */}

            {isLoading && <ResearchProgress currentStage={currentStage} />}

            {/* results */}

            {research && !isLoading && (
                <section className="research-results">

                    {/*  summary */}

                    <ResearchSummary
                        researchTopic={research.research_topic}
                        executiveSummary={research.report.executive_summary}
                        overallPosition={research.report.overall_conclusion}
                        questionCount={research.research_questions.length}
                        findingCount={
                            research.report.sections.reduce(
                                (total, section) =>
                                    total + section.key_findings.length,
                                0
                            )
                        }
                        sourceCount={research.report.sources.length}
                    />
                    {/* research questions */}

                    <section className="research-questions">

                        <div className="section-header">
                            <h2>Research Questions Synthesis</h2>

                            <span>
                                {research.research_questions.length}
                            </span>
                        </div>

                        <div className="question-list">

                            {research.research_questions.map(
                                (researchQuestion, index) => {
                                    const synthesis =
                                        research.syntheses.find(
                                            (item) =>
                                                item.research_question ===
                                                researchQuestion
                                        );

                                    // If synthesis exists, convert it into
                                    // the data structure expected by
                                    // ResearchQuestion.
                                    const questionData: ResearchQuestionData =
                                        synthesis
                                            ? {
                                                research_question:
                                                    synthesis.research_question,

                                                answer:
                                                    synthesis.answer,

                                                overall_position:
                                                    synthesis.overall_position,

                                                confidence:
                                                    synthesis.confidence,

                                                key_findings:
                                                    synthesis.key_findings,

                                                evidence_gaps:
                                                    synthesis.evidence_gaps,
                                            }
                                            : {
                                                research_question:
                                                    researchQuestion,

                                                answer:
                                                    "No synthesis available.",

                                                overall_position:
                                                    "insufficient_evidence",

                                                confidence: 0,

                                                key_findings: [],

                                                evidence_gaps: [
                                                    "No synthesis was generated for this research question.",
                                                ],
                                            };

                                    return (
                                        <ResearchQuestion
                                            key={`${researchQuestion}-${index}`}
                                            question={questionData}
                                            index={index}
                                            isSelected={
                                                selectedQuestion ===
                                                researchQuestion
                                            }
                                            onSelect={
                                                handleQuestionSelect
                                            }
                                        />
                                    );
                                }
                            )}

                        </div>
                    </section>

                    {/* selected question details */}

                    {selectedQuestion && (
                        <section className="research-details">

                            {/* selected question */}

                            <div className="selected-question">

                                <span>
                                    Research Question

                                </span>


                                <h2>
                                    {selectedQuestion}
                                </h2>
                                <span>
                                    (Select any research question above to get the question details)
                                </span>

                            </div>

                            {/* synthesis for selected question*/}

                            {selectedSynthesis && (
                                <div className="synthesis-section">

                                    <ResearchSummary
                                        researchTopic={
                                            research.research_topic
                                        }

                                        executiveSummary={
                                            selectedSynthesis.answer
                                        }

                                        overallPosition={
                                            selectedSynthesis.overall_position
                                        }

                                        questionCount={1}

                                        findingCount={
                                            selectedSynthesis.key_findings.length
                                        }

                                        sourceCount={
                                            selectedSynthesis.source_ids.length
                                        }

                                        evidenceCoverage={
                                            selectedSynthesis.key_findings.length > 0
                                                ? Math.round(
                                                    (
                                                        selectedSynthesis.key_findings
                                                            .filter(
                                                                (finding) =>
                                                                    finding.confidence > 0
                                                            ).length /
                                                        selectedSynthesis.key_findings
                                                            .length
                                                    ) * 100
                                                )
                                                : 0
                                        }
                                    />

                                </div>
                            )}
                            {/* Selected comparison */}
                            {selectedComparison && (
                                <ComparisonCard comparison={selectedComparison} />
                            )}

                            {/* evidence section*/}

                            <section className="evidence-section">

                                <div className="section-header">

                                    <h2>
                                        Evidence
                                    </h2>

                                    <span>
                                        {questionEvidence.length}
                                    </span>

                                </div>


                                {questionEvidence.length === 0 ? (

                                    <p>
                                        No validated evidence was
                                        found for this question.
                                    </p>

                                ) : (

                                    <div className="evidence-list">

                                        {questionEvidence.map(
                                            (evidence, index) => (

                                                <EvidenceCard
                                                    key={`${evidence.source.document_id}-${evidence.source.chunk_id ??
                                                        "no-chunk"
                                                        }-${index}`}

                                                    evidence={evidence}

                                                    isSelected={
                                                        activeEvidence === evidence
                                                    }

                                                    onSelect={
                                                        handleEvidenceSelect
                                                    }
                                                />

                                            )
                                        )}

                                    </div>

                                )}

                            </section>

                            {/*source section */}

                            {activeEvidence && (
                                <section className="source-section">

                                    <div className="section-header">

                                        <h2>Source</h2>

                                    </div>

                                    <SourceCard
                                        source={
                                            activeEvidence.source
                                        }
                                    />

                                </section>
                            )}

                            {/* active evidence taciblity */}

                            {activeEvidence && (
                                <TraceabilityPanel
                                    evidence={activeEvidence}
                                />
                            )}


                        </section>
                    )}
                    {/* final report*/}

                    <FinalReport
                        report={research.report}
                    />
                </section>
            )}

        </main>
    );
};

export default ResearchPage;