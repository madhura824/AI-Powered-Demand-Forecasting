import type {
  ResearchStatus,
  ResearchSummaryProps,
} from "../definitions";

import "../styles/ResearchSummary.css";

const statusConfig: Record<
  ResearchStatus,
  {
    label: string;
    className: string;
  }
> = {
  supported: {
    label: "Supported",
    className:
      "research-summary__status--supported",
  },

  partially_supported: {
    label: "Partially Supported",
    className:
      "research-summary__status--partial",
  },

  insufficient_evidence: {
    label: "Insufficient Evidence",
    className:
      "research-summary__status--insufficient",
  },
};

export default function ResearchSummary({
  researchTopic,
  executiveSummary,
  overallPosition,
  questionCount,
  findingCount,
  sourceCount,
  evidenceCoverage,
}: ResearchSummaryProps) {

  const status =
    statusConfig[overallPosition] ??
    statusConfig.insufficient_evidence;

  const coverage =
    evidenceCoverage !== undefined
      ? Math.min(
        Math.max(evidenceCoverage, 0),
        100
      )
      : undefined;

  return (
    <section className="research-summary">

      {/* header */}

      <div className="research-summary__header">

        <div className="research-summary__heading">

          <span className="research-summary__eyebrow">
            Research Summary
          </span>

          <h2 className="research-summary__title">
            {researchTopic}
          </h2>

        </div>

        <span
          className={`research-summary__status ${status.className}`}
        >

          <span className="research-summary__status-dot" />

          {status.label}

        </span>

      </div>


      {/* executive summary */}

      <div className="research-summary__body">

        <p className="research-summary__text">
          {executiveSummary}
        </p>

      </div>


      {/* research summary stats */}

      <div className="research-summary__stats">

        <div className="research-summary__stat">

          <span className="research-summary__stat-value">
            {questionCount}
          </span>

          <span className="research-summary__stat-label">
            Questions
          </span>

        </div>


        <div className="research-summary__stat">

          <span className="research-summary__stat-value">
            {findingCount}
          </span>

          <span className="research-summary__stat-label">
            Findings
          </span>

        </div>


        <div className="research-summary__stat">

          <span className="research-summary__stat-value">
            {sourceCount}
          </span>

          <span className="research-summary__stat-label">
            Sources
          </span>

        </div>

      </div>


      {/* evidence coverage */}

      {coverage !== undefined && (

        <div className="research-summary__coverage">

          <div className="research-summary__coverage-header">

            <span>
              Evidence coverage
            </span>

            <span>
              {coverage}%
            </span>

          </div>

          <div className="research-summary__coverage-track">

            <div
              className="research-summary__coverage-bar"
              style={{
                width: `${coverage}%`,
              }}
            />

          </div>

        </div>

      )}

    </section>
  );
}