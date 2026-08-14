import type { ResearchStage } from "../definitions";
import "../styles/ResearchProgress.css";

interface ResearchProgressProps {
  currentStage: ResearchStage;
}

const stages = [
  {
    id: "planning",
    label: "Planning",
    description:
      "Breaking down your research question",
  },
  {
    id: "retrieving",
    label: "Retrieving Evidence",
    description:
      "Finding relevant research sources",
  },
  {
    id: "processing",
    label: "Processing Evidence",
    description:
      "Extracting and validating findings",
  },
  {
    id: "comparing",
    label: "Comparing Evidence",
    description:
      "Identifying agreements and contradictions",
  },
  {
    id: "synthesizing",
    label: "Synthesizing",
    description:
      "Building research conclusions",
  },
  {
    id: "completed",
    label: "Research Complete",
    description:
      "Your research report is ready",
  },
] as const;

const getStageIndex = (
  stage: ResearchStage
): number => {
  const index = stages.findIndex(
    (item) => item.id === stage
  );

  return index === -1 ? 0 : index;
};

export default function ResearchProgress({
  currentStage,
}: ResearchProgressProps) {
  const currentIndex =
    getStageIndex(currentStage);

  const isResearchComplete =
    currentStage === "completed";

  return (
    <section className="research-progress">

      {/* HEADER */}

      <div className="research-progress__header">

        <div>
          <span className="research-progress__eyebrow">
            Research Pipeline
          </span>

          <h2 className="research-progress__title">
            {isResearchComplete
              ? "Research complete"
              : "Research in progress"}
          </h2>
        </div>

        <span className="research-progress__step">
          {isResearchComplete
            ? `Step ${stages.length} of ${stages.length}`
            : `Step ${currentIndex + 1} of ${stages.length}`}
        </span>

      </div>

      {/* STAGES */}

      <div className="research-progress__track">

        {stages.map((stage, index) => {

          /*
           * COMPLETED
           *
           * A stage is completed when:
           *
           * 1. Research itself is completed
           *
           * OR
           *
           * 2. Its index is BEFORE the current stage
           */

          const isCompleted =
            isResearchComplete ||
            index < currentIndex;

          /*
           * CURRENT
           *
           * Only the current stage gets
           * the current/active styling.
           *
           * Once research is completed,
           * there is no current stage.
           */

          const isCurrent =
            !isResearchComplete &&
            index === currentIndex;

          return (
            <div
              key={stage.id}
              className={[
                "research-progress__item",
                isCompleted
                  ? "research-progress__item--completed"
                  : "",
                isCurrent
                  ? "research-progress__item--current"
                  : "",
              ]
                .filter(Boolean)
                .join(" ")}
            >

              {/* INDICATOR */}

              <div className="research-progress__indicator">

                {isCompleted
                  ? "✓"
                  : index + 1}

              </div>

              {/* CONTENT */}

              <div className="research-progress__content">

                <span className="research-progress__label">
                  {stage.label}
                </span>

                <span className="research-progress__description">
                  {stage.description}
                </span>

              </div>

              {/* CONNECTOR */}

              {index < stages.length - 1 && (
                <div
                  className={[
                    "research-progress__connector",
                    isCompleted
                      ? "research-progress__connector--completed"
                      : "",
                  ]
                    .filter(Boolean)
                    .join(" ")}
                />
              )}

            </div>
          );
        })}

      </div>

    </section>
  );
}