import type {
  ResearchQuestionData,
} from "../definitions";

import "../styles/ResearchQuestion.css";

interface ResearchQuestionProps {
  question: ResearchQuestionData;
  index: number;

  isSelected?: boolean;

  onSelect?: (
    researchQuestion: string
  ) => void;
}

const statusConfig = {
  supported: {
    label: "Supported",
    className:
      "research-question__status--supported",
  },

  partially_supported: {
    label: "Partially Supported",
    className:
      "research-question__status--partial",
  },

  insufficient_evidence: {
    label: "Insufficient Evidence",
    className:
      "research-question__status--insufficient",
  },
} as const;

export default function ResearchQuestion({
  question,
  index,
  isSelected = false,
  onSelect,
}: ResearchQuestionProps) {
  const status =
    statusConfig[question.overall_position];

  const confidence = Math.round(
    Math.min(
      Math.max(question.confidence, 0),
      1
    ) * 100
  );

  const handleClick = () => {
    onSelect?.(
      question.research_question
    );
  };

  return (
    <article
      className={`research-question ${
        isSelected
          ? "research-question--selected"
          : ""
      }`}
      onClick={handleClick}
    >
      <div className="research-question__header">

        <div className="research-question__number">
          Q{index + 1}
        </div>

        <div className="research-question__heading">

          <span className="research-question__eyebrow">
            Research Question
          </span>

          <h3 className="research-question__title">
            {question.research_question}
          </h3>

        </div>

        <span
          className={`research-question__status ${status.className}`}
        >
          <span className="research-question__status-dot" />

          {status.label}
        </span>

      </div>

      <div className="research-question__answer">

        <span className="research-question__label">
          Answer
        </span>

        <p className="research-question__answer-text">
          {question.answer}
        </p>

      </div>

      <div className="research-question__footer">

        <div className="research-question__confidence">

          <div className="research-question__confidence-header">

            <span>
              Confidence
            </span>

            <span>
              {confidence}%
            </span>

          </div>

          <div className="research-question__confidence-track">

            <div
              className="research-question__confidence-bar"
              style={{
                width: `${confidence}%`,
              }}
            />

          </div>

        </div>

        <div className="research-question__finding-count">

          <span className="research-question__finding-count-value">
            {question.key_findings.length}
          </span>

          <span className="research-question__finding-count-label">
            {question.key_findings.length === 1
              ? "finding"
              : "findings"}
          </span>

        </div>

      </div>

      {question.evidence_gaps.length > 0 && (
        <div className="research-question__gaps">

          <span className="research-question__gaps-title">
            Evidence gaps
          </span>

          <ul className="research-question__gaps-list">

            {question.evidence_gaps.map(
              (gap, gapIndex) => (
                <li key={gapIndex}>
                  {gap}
                </li>
              )
            )}

          </ul>

        </div>
      )}

    </article>
  );
}