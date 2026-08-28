import "../styles/FinalReport.css";

import type {
  ResearchReport,
  ResearchStatus,
} from "../definitions";

interface FinalReportProps {
  report: ResearchReport;
}

const statusConfig = {
  supported: {
    label: "Supported",
    className: "final-report__status--supported",
  },

  partially_supported: {
    label: "Partially Supported",
    className: "final-report__status--partial",
  },

  insufficient_evidence: {
    label: "Insufficient Evidence",
    className: "final-report__status--insufficient",
  },
} as const;

const FinalReport = ({
  report,
}: FinalReportProps) => {

  const status =
    statusConfig[
    report.overall_conclusion as ResearchStatus
    ] ?? statusConfig.insufficient_evidence;

  return (
    <section className="final-report">

      {/* header*/}

      <div className="final-report__header">

        <div>
          <span className="final-report__eyebrow">
            Research Report
          </span>

          <h2 className="final-report__title">
            Final Research Report
          </h2>

          <p className="final-report__topic">
            {report.research_topic}
          </p>
        </div>

        <span
          className={`final-report__status ${status.className}`}
        >
          <span className="final-report__status-dot" />

          {status.label}
        </span>

      </div>


      {/* executive summary*/}

      <section className="final-report__section final-report__executive">

        <div className="final-report__section-header">

          <span className="final-report__section-number">
            01
          </span>

          <div>
            <span className="final-report__section-eyebrow">
              Overview
            </span>

            <h3>
              Executive Summary
            </h3>
          </div>

        </div>

        <p className="final-report__summary">
          {report.executive_summary}
        </p>

      </section>


      {/* research findings*/}

      <section className="final-report__section">

        <div className="final-report__section-header">

          <span className="final-report__section-number">
            02
          </span>

          <div>
            <span className="final-report__section-eyebrow">
              Question Analysis
            </span>

            <h3>
              Research Findings
            </h3>
          </div>

        </div>


        <div className="final-report__questions">

          {report.sections.map(
            (section, index) => {

              const sectionStatus =
                statusConfig[
                section.overall_position as ResearchStatus
                ] ?? statusConfig.insufficient_evidence;

              const confidence = Math.round(
                Math.min(
                  Math.max(section.confidence, 0),
                  1
                ) * 100
              );

              return (
                <article
                  key={`${section.research_question}-${index}`}
                  className="final-report__question"
                >

                  {/* Question Header */}

                  <div className="final-report__question-header">

                    <div className="final-report__question-number">
                      Q{index + 1}
                    </div>

                    <div className="final-report__question-content">

                      <h4>
                        {section.research_question}
                      </h4>

                      <span
                        className={`final-report__question-status ${sectionStatus.className}`}
                      >
                        {sectionStatus.label}
                      </span>

                    </div>

                  </div>


                  {/* answer */}

                  <div className="final-report__answer">

                    <span className="final-report__content-label">
                      Answer
                    </span>

                    <p>
                      {section.answer}
                    </p>

                  </div>


                  {/* confidence - percentage */}

                  <div className="final-report__confidence">

                    <div className="final-report__confidence-header">

                      <span>
                        Confidence
                      </span>

                      <span>
                        {confidence}%
                      </span>

                    </div>

                    <div className="final-report__confidence-track">

                      <div
                        className="final-report__confidence-bar"
                        style={{
                          width: `${confidence}%`,
                        }}
                      />

                    </div>

                  </div>


                  {/* Key Findings */}

                  {section.key_findings.length > 0 && (
                    <div className="final-report__findings">

                      <span className="final-report__content-label">
                        Key Findings
                      </span>

                      <ul>

                        {section.key_findings.map(
                          (finding, findingIndex) => (
                            <li key={findingIndex}>

                              <span className="final-report__bullet">
                                •
                              </span>

                              <div>

                                <span>
                                  {finding.finding}
                                </span>

                                <span className="final-report__finding-confidence">
                                  {Math.round(
                                    Math.min(
                                      Math.max(
                                        finding.confidence,
                                        0
                                      ),
                                      1
                                    ) * 100
                                  )}% confidence
                                </span>

                              </div>

                            </li>
                          )
                        )}

                      </ul>

                    </div>
                  )}


                  {/* Evidence Gaps */}

                  {section.evidence_gaps.length > 0 && (
                    <div className="final-report__gaps">

                      <span className="final-report__content-label">
                        Evidence Gaps
                      </span>

                      <ul>

                        {section.evidence_gaps.map(
                          (gap, gapIndex) => (
                            <li key={gapIndex}>
                              <span className="final-report__gap-icon">
                                !
                              </span>

                              <span>
                                {gap}
                              </span>
                            </li>
                          )
                        )}

                      </ul>

                    </div>
                  )}

                </article>
              );
            }
          )}

        </div>

      </section>


      {/* overall conculsion */}

      <section className="final-report__section">

        <div className="final-report__section-header">

          <span className="final-report__section-number">
            03
          </span>

          <div>
            <span className="final-report__section-eyebrow">
              Synthesis
            </span>

            <h3>
              Overall Conclusion
            </h3>
          </div>

        </div>

        <div className="final-report__conclusion">
          <p>
            {report.overall_conclusion}
          </p>
        </div>

      </section>


      {/* limitation */}

      {report.limitations.length > 0 && (
        <section className="final-report__section">

          <div className="final-report__section-header">

            <span className="final-report__section-number">
              04
            </span>

            <div>
              <span className="final-report__section-eyebrow">
                Research Constraints
              </span>

              <h3>
                Limitations
              </h3>
            </div>

          </div>

          <ul className="final-report__limitations">

            {report.limitations.map(
              (limitation, index) => (
                <li key={index}>
                  <span className="final-report__limitation-icon">
                    !
                  </span>

                  <span>
                    {limitation}
                  </span>
                </li>
              )
            )}

          </ul>

        </section>
      )}


      {/* sources */}

      <section className="final-report__section final-report__sources-section">

        <div className="final-report__section-header">

          <span className="final-report__section-number">
            05
          </span>

          <div>
            <span className="final-report__section-eyebrow">
              References
            </span>

            <h3>
              Sources
            </h3>
          </div>

          <span className="final-report__source-count">
            {report.sources.length}
            {" "}
            {report.sources.length === 1
              ? "source"
              : "sources"}
          </span>

        </div>

        <div className="final-report__sources">

          {report.sources.map(
            (source, index) => (
              <article
                key={`${source.document_id}-${source.chunk_id ?? index}`}
                className="final-report__source"
              >

                <div className="final-report__source-index">
                  {index + 1}
                </div>

                <div className="final-report__source-content">

                  <h4>
                    {source.title}
                  </h4>

                  <p className="final-report__source-authors">
                    {source.authors.join(", ")}
                  </p>

                  <div className="final-report__source-meta">

                    <span>
                      {source.year}
                    </span>

                    <span>
                      {source.document_id}
                    </span>

                    {source.page_number !== undefined && (
                      <span>
                        Page {source.page_number}
                      </span>
                    )}

                  </div>

                </div>

                {source.source_url && (
                  <a
                    href={source.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="final-report__source-link"
                    aria-label={`Open ${source.title}`}
                  >
                    ↗
                  </a>
                )}

              </article>
            )
          )}

        </div>

      </section>

    </section>
  );
};

export default FinalReport;