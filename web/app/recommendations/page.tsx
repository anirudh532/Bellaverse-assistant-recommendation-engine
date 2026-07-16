"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useDoctor } from "@/lib/doctor-context";
import type { RecommendationItem } from "@/lib/types";
import RecommendationCard from "@/components/RecommendationCard";

export default function RecommendationsPage() {
  const { doctorId } = useDoctor();
  const [items, setItems] = useState<RecommendationItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!doctorId) return;
    setLoading(true);
    setError(null);
    api
      .getFeed(doctorId)
      .then(setItems)
      .catch((e) => setError(String(e)))
      .finally(() => setLoading(false));
  }, [doctorId]);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">For You</h1>
        <p className="text-sm text-slate-500">
          Personalized via a rules + ML-blended scoring engine (no LLM in the loop) - discussions,
          articles, and clinical cases ranked for this doctor.
        </p>
      </div>

      {!doctorId && <p className="text-sm text-slate-500">Select a doctor from the top nav to see recommendations.</p>}
      {loading && <p className="text-sm text-slate-500">Scoring candidates...</p>}
      {error && <p className="text-sm text-red-500">Couldn't load recommendations ({error}).</p>}
      {!loading && doctorId && items.length === 0 && !error && (
        <p className="text-sm text-slate-500">No recommendations yet - seed the database from the Home page.</p>
      )}

      <div className="grid sm:grid-cols-2 gap-4">
        {items.map((item) => (
          <RecommendationCard key={`${item.content_type}-${item.content_id}`} item={item} />
        ))}
      </div>
    </div>
  );
}
