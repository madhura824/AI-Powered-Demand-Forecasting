import { useState } from "react";
import "../styles/TraceabilityPanel.css";
import type { ValidatedEvidence } from "../definitions";

interface TraceabilityPanelProps {
  evidence: ValidatedEvidence;
}

const TraceabilityPanel = ({
  evidence,
}: TraceabilityPanelProps) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const source = evidence.source;

  return (
    <section className="traceability-panel">
      <button
        type="button"
        className="traceability-panel__header"
        onClick={() => setIsExpanded(!isExpanded)}
        aria-expanded={isExpanded}
      >
        <div className="traceability-panel__heading">
          <div className="traceability-panel__icon">
            ✓
          </div>

          <div>
            <span className="traceability-panel__label">
              Traceability
            </span>

            <h3>
              Evidence source chain
            </h3>
          </div>
        </div>

        <span
          className={`traceability-panel__chevron ${
            isExpanded
              ? "traceability-panel__chevron--open"
              : ""
          }`}
        >
          ↓
        </span>
      </button>

      {isExpanded && (
        <div className="traceability-panel__content">

          {/* Question */}
          <div className="traceability-step">
            <div className="traceability-step__marker">
              1
            </div>

            <div className="traceability-step__content">
              <span className="traceability-step__label">
                Research question
              </span>

              <p>
                {evidence.research_question}
              </p>
            </div>
          </div>

          <div className="traceability-line" />

          {/* Claim */}
          <div className="traceability-step">
            <div className="traceability-step__marker">
              2
            </div>

            <div className="traceability-step__content">
              <span className="traceability-step__label">
                Extracted claim
              </span>

              <p>
                {evidence.claim}
              </p>
            </div>
          </div>

          <div className="traceability-line" />

          {/* Evidence */}
          <div className="traceability-step">
            <div className="traceability-step__marker">
              3
            </div>

            <div className="traceability-step__content">
              <span className="traceability-step__label">
                Supporting evidence
              </span>

              <blockquote>
                "{evidence.evidence}"
              </blockquote>
            </div>
          </div>

          <div className="traceability-line" />

          {/* Validation */}
          <div className="traceability-step">
            <div className="traceability-step__marker">
              4
            </div>

            <div className="traceability-step__content">
              <span className="traceability-step__label">
                Validation
              </span>

              <div className="traceability-validation">
                <span
                  className={
                    evidence.validation.supported
                      ? "traceability-validation__status traceability-validation__status--supported"
                      : "traceability-validation__status traceability-validation__status--unsupported"
                  }
                >
                  {evidence.validation.supported
                    ? "Validated"
                    : "Not validated"}
                </span>

                <span className="traceability-validation__confidence">
                  {Math.round(evidence.confidence * 100)}%
                  confidence
                </span>
              </div>

              <p className="traceability-validation__reason">
                {evidence.validation.reason}
              </p>
            </div>
          </div>

          <div className="traceability-line" />

          {/* Source */}
          <div className="traceability-step">
            <div className="traceability-step__marker">
              5
            </div>

            <div className="traceability-step__content">
              <span className="traceability-step__label">
                Source
              </span>

              <h4>
                {source.title}
              </h4>

              <p className="traceability-source__authors">
                {source.authors.join(", ")}
              </p>

              <div className="traceability-source__metadata">
                <span>
                  {source.document_id}
                </span>

                <span>
                  Page {source.page_number}
                </span>

                <span>
                  {source.chunk_id}
                </span>
              </div>

              <a
                href={source.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="traceability-source__link"
              >
                Open original source ↗
              </a>
            </div>
          </div>

        </div>
      )}
    </section>
  );
};

export default TraceabilityPanel;