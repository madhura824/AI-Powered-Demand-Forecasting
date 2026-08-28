import { useState } from "react";
import "../styles/ResearchInput.css";

interface ResearchInputProps {
  onSubmit: (question: string) => void;
  loading?: boolean;
}
const exampleQuestions = [
  "How is AI transforming retail demand forecasting?",
  "What are the benefits of AI in supply chain forecasting?",
  "How does machine learning compare with traditional forecasting methods?",
];

export default function ResearchInput({
  onSubmit,
  loading = false,
}: ResearchInputProps) {
  const [question, setQuestion] = useState("");

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || loading) {
      return;
    }

    onSubmit(trimmedQuestion);
  };

  const handleExampleClick = (example: string) => {
    setQuestion(example);
  };

  return (
    <div className="research-input">
      <div className="research-input__header">
        <div className="research-input__eyebrow">
          <span className="research-input__dot" />
          Retail Demand Enteprise AI Research Agent
        </div>

        <h1 className="research-input__title">
          Turn a question into
          <span> evidence-backed research.</span>
        </h1>

        <p className="research-input__description">
          Ask a research question and get structured findings, validated
          evidence, and complete source traceability.
        </p>
      </div>

      <form
        className="research-input__form"
        onSubmit={handleSubmit}
      >
        <div className="research-input__card">
          <div className="research-input__label-row">
            <label htmlFor="research-question">
              Research question
            </label>

            <span>
              {question.length}/500
            </span>
          </div>

          <textarea
            id="research-question"
            value={question}
            maxLength={500}
            rows={5}
            disabled={loading}
            placeholder="What would you like to research?"
            onChange={(event) => setQuestion(event.target.value)}
          />

          <div className="research-input__footer">
            <span className="research-input__hint">
              Be specific for more relevant evidence.
            </span>

            <button
              type="submit"
              disabled={!question.trim() || loading}
              className="research-input__button"
              onClick={() => handleSubmit}
            >
              {loading ? (
                <>
                  <span className="research-input__spinner" />
                  Researching
                </>
              ) : (
                <>
                  Conduct research
                  <span className="research-input__arrow">
                    →
                  </span>
                </>
              )}
            </button>
          </div>
        </div>
      </form>

      <div className="research-input__examples">
        <span className="research-input__examples-label">
          Try an example
        </span>

        <div className="research-input__example-list">
          {exampleQuestions.map((example) => (
            <button
              key={example}
              type="button"
              onClick={() => handleExampleClick(example)}
              disabled={loading}
            >
              {example}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}