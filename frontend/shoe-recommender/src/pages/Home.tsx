import './Home.css'
import { useState } from "react";
import PreferenceForm from "@/components/PreferenceForm";
import ResultsPanel from "@/components/ResultsPanel";
import type { Recommendation } from '@/client/types.gen';

export default function Home() {
  const [recommendations, setRecommendations] =
    useState<Recommendation[] | null>(null);

  return (
    <main className="min-h-screen bg-gray-50 text-gray-900">
      <div className="mx-auto max-w-screen-2xl px-4 py-6 sm:px-6 lg:px-8">
        <header className="mb-6">
          <h1 id="page-header" className="text-3xl font-bold">Find Your Running Shoes</h1>
          <p className="mt-2 text-gray-600">
            Set your preferences and explore matching shoes.
          </p>
        </header>

        <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[minmax(340px,420px)_minmax(0,1fr)]">
          <section className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
            <h2 className="mb-4 text-xl font-semibold section-header">Your Preferences</h2>
            <PreferenceForm onDataLoaded={setRecommendations} />
          </section>

          <section className="min-w-0 rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
            <h2 className="mb-4 text-xl font-semibold section-header">Your Recommendations</h2>
            <ResultsPanel data={recommendations} />
          </section>
        </div>
      </div>
    </main>
  );
}