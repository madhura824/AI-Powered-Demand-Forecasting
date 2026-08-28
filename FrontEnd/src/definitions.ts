export interface ResearchRequest {
  question: string;
}

export interface Source {
  document_id: string;
  title: string;
  authors: string[];
  page_number?: number;
  source_url: string;
  chunk_id?: string;
  year: number;
  retrieval_distance?: number;
}

export interface Validation {
  supported: boolean;
  reason: string;
}

export interface ValidatedEvidence {
  research_question: string;
  claim: string;
  evidence: string;
  evidence_type: string;
  confidence: number;
  validation: Validation;
  source: Source;
}

export interface ComparisonAgreement {
  finding: string;
  evidence_indices: number[];
}
export interface ComparisonDisagreement {
  finding?: string;
  evidence_indices?: number[];
}

export interface ComparisonPerspective {
  perspective: string;
  evidence_indices: number[];
}
export interface ComparisonCoverage {
  covered_aspects: string[];
  missing_aspects: string[];
}
export interface ComparisonDisagreement {
  finding?: string;
  evidence_indices?: number[];
}

export interface ComparisonPerspective {
  perspective: string;
  evidence_indices: number[];
}

export interface Comparison {
  comparison_id: string;
  research_question: string;

  comparison: {
    overall_position: ResearchStatus;

    coverage: ComparisonCoverage;

    agreements: ComparisonAgreement[];

    disagreements: ComparisonDisagreement[];

    different_perspectives: ComparisonPerspective[];
  };

  sources: Source[];
}

export interface KeyFinding {
  finding: string;
  source_ids: string[];
  confidence: number;
}

export interface Synthesis {
  synthesis_id: string;

  research_topic: string;

  research_question: string;

  answer: string;

  key_findings: ResearchQuestionFinding[];

  evidence_gaps: string[];

  overall_position: ResearchQuestionStatus;

  confidence: number;

  source_ids: string[];
}
export interface ReportSection {
  research_question: string;

  answer: string;

  overall_position: string;

  confidence: number;

  key_findings: KeyFinding[];

  evidence_gaps: string[];

  comparison: {
    agreements: ComparisonAgreement[];
    disagreements: ComparisonDisagreement[];
    different_perspectives: ComparisonPerspective[];
  };

  sources: Source[];
}

export interface ResearchReport {
  report_id: string;

  research_topic: string;

  executive_summary: string;

  sections: ReportSection[];

  overall_conclusion: ResearchStatus;

  limitations: string[];

  sources: Source[];
}

export interface ResearchResponse {
  research_topic: string;

  research_questions: string[];

  validated_evidence: ValidatedEvidence[];

  comparisons: Comparison[];

  syntheses: Synthesis[];

  report: ResearchReport;
}
export type ResearchStage =
  | "planning"
  | "retrieving"
  | "processing"
  | "comparing"
  | "synthesizing"
  | "reporting"
  | "completed";


export type ResearchStatus =
  | "supported"
  | "partially_supported"
  | "insufficient_evidence";

export interface ResearchSummaryProps {
  researchTopic: string;
  executiveSummary: string;
  overallPosition: ResearchStatus;
  questionCount: number;
  findingCount: number;
  sourceCount: number;
  evidenceCoverage?: number;
}


export type ResearchQuestionStatus =
  | "supported"
  | "partially_supported"
  | "insufficient_evidence";

export interface ResearchQuestionFinding {
  finding: string;
  source_ids: string[];
  confidence: number;
}

export interface ResearchQuestionData {
  research_question: string;
  answer: string;
  overall_position: ResearchQuestionStatus;
  confidence: number;
  key_findings: ResearchQuestionFinding[];
  evidence_gaps: string[];
}
