import { useState } from "react";
import type { RecommendationCardProps } from "@/types";

/**
 * Helper to display the value with the specified unit.
 * @param value 
 * @param unit 
 * @returns 
 */
function formatSpec(
  value: number | undefined,
  unit: string,
): string {
  return value == undefined ? "N/A" : `${value} ${unit}`;
}

/**
 * Helper to display the ride specification. 
 * Capitalizes the first letter of the value.
 * @param value 
 * @param unit 
 * @returns 
 */
function formatRideSpec(
  value: string | undefined
): string {
  return value == undefined ? "N/A" : value.charAt(0).toUpperCase() + value.slice(1);
}

/**
 * Result card to display a single shoe recommendation.
 * @param recommendation: the shoe recommendation
 * @returns 
 */
export default function RecommendationCard({
  recommendation,
}: RecommendationCardProps) {
  const { shoe, score, pros, cons } = recommendation;

  // state variable to toggle expanding shoe reasons/tradeoffs
  const [isReasonsShown, setIsReasonsShown] = useState(true);

  const scorePercent = Math.round(score * 100);

  return (
    <article className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm transition-all duration-200 hover:border-gray-300 hover:shadow-md sm:p-6">
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-500">
            {shoe.brand}
          </p>

          <h2 className="mt-1 text-xl font-bold tracking-tight text-gray-900 sm:text-2xl">
            {/* mt-1 text-xl font-bold tracking-tight text-gray-900 sm:text-2xl */}
            {shoe.model}
          </h2>

          <p className="mt-2 text-sm capitalize text-gray-500">
            {shoe.use_case} running <span className="mx-1 text-gray-300">·</span>
            {shoe.terrain}
          </p>
        </div>

        {/* Match score */}
        <div className="shrink-0 rounded-lg border border-emerald-100 bg-emerald-50 px-4 py-3 text-center">
          <p className="text-2xl font-bold tracking-tight text-emerald-700">
            {scorePercent}%
          </p>
          <p className="mt-0.5 text-xs font-medium text-emerald-700">
            Match
          </p>
        </div>
      </div>

      {/* Physical specifications */}
      <div className="my-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[
          { label: "Weight", value: formatSpec(shoe.weight_g, "g") },
          { label: "Heel stack", value: formatSpec(shoe.heel_stack_mm, "mm") },
          {
            label: "Forefoot stack",
            value: formatSpec(shoe.forefoot_stack_mm, "mm"),
          },
          {
            label: "Heel-to-toe drop",
            value: formatSpec(shoe.drop_mm, "mm"),
          },
        ].map((spec) => (
          <div
            key={spec.label}
            className="rounded-lg border border-gray-100 bg-gray-50 px-3 py-3"
          >
            <p className="text-xs font-medium text-gray-500">
              {spec.label}
            </p>
            <p className="mt-1.5 font-semibold text-gray-900">
              {spec.value}
            </p>
          </div>
        ))}
      </div>

      {/* Ride specifications */}
      <div className="my-5 grid grid-cols-2 gap-3 sm:grid-cols-3">
        {[
          { label: "Cushioning", value: formatRideSpec(shoe.cushion) },
          { label: "Plate", value: formatRideSpec(shoe.plate) },
          {
            label: "Responsiveness",
            value: formatRideSpec(shoe.responsiveness),
          }
        ].map((spec) => (
          <div
            key={spec.label}
            className="rounded-lg border border-gray-100 bg-gray-50 px-3 py-3"
          >
            <p className="text-xs font-medium text-gray-500">
              {spec.label}
            </p>
            <p className="mt-1.5 font-semibold text-gray-900">
              {spec.value}
            </p>
          </div>
        ))}
      </div>


      {/* Shoe Pros & Cons: Collapsible upon click */}
      
      {/* button to toggle reasons/tradeoffs */}
      <button onClick={() => setIsReasonsShown(!isReasonsShown)}>
        {isReasonsShown ? 'Hide Details' : 'Show Details'}
      </button>

      {isReasonsShown && (
        <div className="shoe-details">
          <div className="border-t border-gray-100 pt-4">
            <h3 className="text-sm font-semibold text-gray-900">
              Why you'll like it
            </h3>

            {pros.length > 0 ? (
              <ul className="mt-3 space-y-2">
                {pros.map((reason, index) => (
                  <li
                    key={`${index}-${reason}`}
                    className="flex items-start gap-2.5 text-sm leading-6 text-gray-600"
                  >
                    <span
                      aria-hidden="true"
                      className="mt-1 flex size-5 shrink-0 items-center justify-center rounded-full bg-emerald-100 text-xs font-semibold text-emerald-700"
                    >
                      ✓
                    </span>
                    <span>{reason}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-2 text-sm text-gray-500">
                No recommendation reasons available.
              </p>
            )}
          </div>

          <div className="mt-4 border-t border-gray-100 pt-4">
            <h3 className="text-sm font-semibold text-gray-900">
              Potential tradeoffs
            </h3>

            {cons.length > 0 ? (
              <ul className="mt-3 space-y-2">
                {cons.map((reason, index) => (
                  <li
                    key={`${index}-${reason}`}
                    className="flex items-start gap-2.5 text-sm leading-6 text-gray-600"
                  >
                    <span
                      aria-hidden="true"
                      className="mt-1 flex size-5 shrink-0 items-center justify-center rounded-full bg-amber-100 text-xs font-bold text-amber-700"
                    >
                      !
                    </span>
                    <span>{reason}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-2 text-sm text-gray-500">
                No tradeoffs available.
              </p>
            )}
          </div>
        </div>
      )}

    </article>
  );
}
