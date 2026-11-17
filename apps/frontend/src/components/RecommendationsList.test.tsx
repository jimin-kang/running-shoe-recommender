// Runtime validation coverage for: recommendation list rendering
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { Recommendation } from "@/client/types.gen";
import RecommendationsList from "@/components/RecommendationsList";

const recommendation: Recommendation = {
  shoe: {
    id: 1,
    brand: "Example",
    model: "Daily Runner",
    weight_g: 260,
    heel_stack_mm: 35,
    forefoot_stack_mm: 30,
    drop_mm: 5,
    use_case: "daily",
    terrain: "road",
    plate: "none",
    cushion: "medium",
    responsiveness: "medium",
  },
  score: 0.85,
  pros: ["Comfortable cushioning"],
  cons: ["Heavier than average"],
  breakdown: [],
};

describe("RecommendationsList", () => {
  it("shows a helpful message when there are no recommendations", () => {
    const markup = renderToStaticMarkup(
      createElement(RecommendationsList, { recommendations: [] }),
    );

    expect(markup).toContain("No matching shoes found.");
  });

  it("renders a recommendation card with shoe details and match score", () => {
    const markup = renderToStaticMarkup(
      createElement(RecommendationsList, { recommendations: [recommendation] }),
    );

    expect(markup).toContain("Example");
    expect(markup).toContain("Daily Runner");
    expect(markup).toContain("85%");
    expect(markup).toContain("260 g");
    expect(markup).toContain("Comfortable cushioning");
    expect(markup).toContain("Heavier than average");
  });

  it("renders unavailable shoe measurements as N/A", () => {
    const missingMeasurements = {
      ...recommendation,
      shoe: { ...recommendation.shoe, weight_g: null },
    };
    const markup = renderToStaticMarkup(
      createElement(RecommendationsList, {
        recommendations: [missingMeasurements],
      }),
    );

    expect(markup).toContain("N/A");
  });
});
