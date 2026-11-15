import type { Recommendation } from "@/client/types.gen";
import RecommendationsList from "@/components/RecommendationsList";

type ResultsPanelProps = {
  data: Recommendation[] | null;
};

export default function ResultsPanel({ data }: ResultsPanelProps) {
  if (data === null) {
    return (
      <div className="py-12 text-center">
        <p className="mt-2 text-sm text-gray-500">
          Submit your preferences to find shoes that match.
        </p>
      </div>
    );
  }

  return <RecommendationsList recommendations={data} />;
}