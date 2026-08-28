import "../styles/EvidenceCard.css";

import type {
  ValidatedEvidence,
} from "../definitions";

interface EvidenceCardProps {
  evidence: ValidatedEvidence;

  isSelected?: boolean;

  onSelect?: (
    evidence: ValidatedEvidence
  ) => void;
}

const EvidenceCard = ({
  evidence,
  isSelected = false,
  onSelect,
}: EvidenceCardProps) => {

  const handleClick = () => {
    onSelect?.(evidence);
  };

  const confidence = Math.round(
    Math.min(
      Math.max(evidence.confidence, 0),
      1
    ) * 100
  );

  return (
    <article
      className={`evidence-card ${isSelected
        ? "evidence-card--selected"
        : ""
        }`}
      onClick={handleClick}
    >

      {/* header */}

      <div className="evidence-card__header">

        <div>

          <span className="evidence-card__label">
            Evidence
          </span>

          <h3 className="evidence-card__claim">
            {evidence.claim}
          </h3>

        </div>


        {/* confidence Percent */}

        <div className="evidence-card__confidence">

          <span>
            Confidence
          </span>

          <strong>
            {confidence}%
          </strong>

        </div>

      </div>


      {/* evidence */}

      <div className="evidence-card__section">

        <span className="evidence-card__section-title">
          Supporting evidence
        </span>

        <blockquote>
          "{evidence.evidence}"
        </blockquote>

      </div>


      {/* validation - points */}

      <div
        className={`evidence-card__validation ${evidence.validation.supported
          ? "evidence-card__validation--supported"
          : "evidence-card__validation--unsupported"
          }`}
      >

        <div className="evidence-card__validation-header">

          <span className="evidence-card__validation-title">
            Validation
          </span>

          <span className="evidence-card__status">

            <span className="evidence-card__status-dot" />

            {evidence.validation.supported
              ? "Validated"
              : "Not validated"}

          </span>

        </div>

        <p className="evidence-card__validation-reason">
          {evidence.validation.reason}
        </p>

      </div>


      {/* footer */}

      <div className="evidence-card__footer">

        <div className="evidence-card__type">

          <span className="evidence-card__dot" />

          {evidence.evidence_type}

        </div>

      </div>

    </article>
  );
};

export default EvidenceCard;