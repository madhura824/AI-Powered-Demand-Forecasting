import type { Comparison } from "../definitions";

import "../styles/ComparisonCard.css";

interface ComparisonCardProps {
    comparison: Comparison;
}

const statusConfig = {
    supported: {
        label: "Supported",
        className: "comparison-card__status--supported",
    },

    partially_supported: {
        label: "Partially Supported",
        className: "comparison-card__status--partial",
    },

    insufficient_evidence: {
        label: "Insufficient Evidence",
        className: "comparison-card__status--insufficient",
    },
} as const;

export default function ComparisonCard({
    comparison,
}: ComparisonCardProps) {
    const {
        overall_position,
        coverage,
        agreements,
        disagreements,
        different_perspectives,
    } = comparison.comparison;

    const status =
        statusConfig[overall_position as keyof typeof statusConfig] ??
        statusConfig.insufficient_evidence;

    return (
        <section className="comparison-card">

            {/* header */}
            <div className="comparison-card__header">

                <div>
                    <span className="comparison-card__eyebrow">
                        Analysis
                    </span>

                    <h2 className="comparison-card__title">
                        Comparison & Findings
                    </h2>

                    <p className="comparison-card__description">
                        Cross-source comparison of the evidence
                        gathered for this research question.
                    </p>
                </div>

                <span
                    className={`comparison-card__status ${status.className}`}
                >
                    <span className="comparison-card__status-dot" />

                    {status.label}
                </span>

            </div>

            {/* coverage information */}
            <div className="comparison-card__section">

                <div className="comparison-card__section-header">
                    <h3>Evidence Coverage</h3>
                </div>

                <div className="comparison-card__coverage">

                    <div className="comparison-card__coverage-column">

                        <span className="comparison-card__label">
                            Covered aspects
                        </span>

                        {coverage.covered_aspects.length > 0 ? (
                            <ul className="comparison-card__list">

                                {coverage.covered_aspects.map(
                                    (aspect, index) => (
                                        <li key={index}>
                                            <span className="comparison-card__list-icon comparison-card__list-icon--covered">
                                                ✓
                                            </span>

                                            <span>{aspect}</span>
                                        </li>
                                    )
                                )}

                            </ul>
                        ) : (
                            <p className="comparison-card__empty">
                                No covered aspects identified.
                            </p>
                        )}

                    </div>

                    <div className="comparison-card__coverage-column">

                        <span className="comparison-card__label">
                            Missing aspects
                        </span>

                        {coverage.missing_aspects.length > 0 ? (
                            <ul className="comparison-card__list">

                                {coverage.missing_aspects.map(
                                    (aspect, index) => (
                                        <li key={index}>
                                            <span className="comparison-card__list-icon comparison-card__list-icon--missing">
                                                !
                                            </span>

                                            <span>{aspect}</span>
                                        </li>
                                    )
                                )}

                            </ul>
                        ) : (
                            <p className="comparison-card__empty">
                                No missing aspects identified.
                            </p>
                        )}

                    </div>

                </div>

            </div>

            {/* aggrments-information */}
            <div className="comparison-card__section">

                <div className="comparison-card__section-header">

                    <h3>Agreements</h3>

                    <span className="comparison-card__count">
                        {agreements.length}
                    </span>

                </div>

                {agreements.length > 0 ? (
                    <ul className="comparison-card__finding-list">

                        {agreements.map(
                            (agreement, index) => (
                                <li
                                    key={index}
                                    className="comparison-card__finding"
                                >
                                    {agreement.finding}
                                </li>
                            )
                        )}

                    </ul>
                ) : (
                    <p className="comparison-card__empty">
                        No agreements identified across the
                        available evidence.
                    </p>
                )}

            </div>

            {/* disagreements information*/}
            <div className="comparison-card__section">

                <div className="comparison-card__section-header">

                    <h3>Disagreements</h3>

                    <span className="comparison-card__count">
                        {disagreements.length}
                    </span>

                </div>

                {disagreements.length > 0 ? (
                    <ul className="comparison-card__finding-list">

                        {disagreements.map(
                            (disagreement, index) => (
                                <li
                                    key={index}
                                    className="comparison-card__finding"
                                >
                                    {disagreement.finding ??
                                        "Conflicting findings identified in the evidence."}
                                </li>
                            )
                        )}

                    </ul>
                ) : (
                    <p className="comparison-card__empty">
                        No disagreements identified across the
                        available evidence.
                    </p>
                )}

            </div>

            {/* Different Perspectives Information */}
            <div className="comparison-card__section">

                <div className="comparison-card__section-header">

                    <h3>Different Perspectives</h3>

                    <span className="comparison-card__count">
                        {different_perspectives.length}
                    </span>

                </div>

                {different_perspectives.length > 0 ? (
                    <ul className="comparison-card__finding-list">

                        {different_perspectives.map(
                            (perspective, index) => (
                                <li
                                    key={index}
                                    className="comparison-card__finding"
                                >
                                    {perspective.perspective}
                                </li>
                            )
                        )}

                    </ul>
                ) : (
                    <p className="comparison-card__empty">
                        No distinct perspectives identified.
                    </p>
                )}

            </div>

        </section>
    );
}       