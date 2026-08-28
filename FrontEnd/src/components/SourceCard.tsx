import "../styles/SourceCard.css";
import type { ValidatedEvidence } from "../definitions";

interface SourceCardProps {
  source: ValidatedEvidence["source"];
}

const SourceCard = ({ source }: SourceCardProps) => {
  return (
    <article className="source-card">
      <div className="source-card__header">
        <div>
          <span className="source-card__label">Source</span>

          <h3 className="source-card__title">
            {source.title}
          </h3>
        </div>

        <span className="source-card__year">
          {source.year}
        </span>
      </div>

      <div className="source-card__authors">
        {source.authors.join(", ")}
      </div>

      <div className="source-card__metadata">

        <div className="source-card__meta">
          <span className="source-card__meta-label">
            Document
          </span>

          <span className="source-card__meta-value">
            {source.document_id}
          </span>
        </div>

        <div className="source-card__meta">
          <span className="source-card__meta-label">
            Page
          </span>

          <span className="source-card__meta-value">
            {source.page_number ?? "Not available"}
          </span>
        </div>

        <div className="source-card__meta">
          <span className="source-card__meta-label">
            Chunk
          </span>

          <span className="source-card__meta-value">
            {source.chunk_id ?? "Not available"}
          </span>
        </div>

      </div>

      <div className="source-card__footer">
        <a
          href={source.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="source-card__link"
        >
          View original source
          <span aria-hidden="true">↗</span>
        </a>
      </div>
    </article>
  );
};

export default SourceCard;