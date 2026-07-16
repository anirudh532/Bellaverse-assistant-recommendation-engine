"use client";

import { useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { useDoctor } from "@/lib/doctor-context";
import type { RecommendationItem } from "@/lib/types";

const TYPE_LABEL: Record<string, string> = {
  forum_post: "Forum Discussion",
  article: "Article",
  clinical_case: "Clinical Case",
};

export default function RecommendationCard({ item }: { item: RecommendationItem }) {
  const { doctorId } = useDoctor();
  const [feedbackGiven, setFeedbackGiven] = useState<"more" | "less" | null>(null);
  const [showBreakdown, setShowBreakdown] = useState(false);

  const sendFeedback = async (positive: boolean) => {
    if (!doctorId) return;
    await api.submitFeedback({
      doctor_id: doctorId,
      content_type: item.content_type,
      content_id: item.content_id,
      feedback: positive ? "more_like_this" : "less_like_this",
    });
    setFeedbackGiven(positive ? "more" : "less");
  };

  const href = item.content_type === "forum_post" ? `/forum/${item.content_id}` : null;

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-1">
        <span className="badge bg-brand-50 text-brand-600">{TYPE_LABEL[item.content_type] || item.content_type}</span>
        <span className="text-xs text-slate-400">score {(item.final_score * 100).toFixed(0)}</span>
      </div>
      {href ? (
        <Link href={href} className="hover:text-brand-600">
          <h3 className="font-semibold text-slate-800">{item.title}</h3>
        </Link>
      ) : (
        <h3 className="font-semibold text-slate-800">{item.title}</h3>
      )}
      <p className="text-sm text-slate-500 mt-1 line-clamp-2">{item.snippet}</p>

      <div className="flex items-center gap-2 flex-wrap mt-2">
        {item.tags.slice(0, 3).map((t) => (
          <span key={t} className="badge">{t.replace(/_/g, " ")}</span>
        ))}
      </div>

      <p className="text-xs text-slate-400 italic mt-3">{item.explanation}</p>

      <button
        className="text-xs text-brand-600 mt-1 underline"
        onClick={() => setShowBreakdown((v) => !v)}
      >
        {showBreakdown ? "Hide score breakdown" : "Why recommended?"}
      </button>

      {showBreakdown && (
        <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-1 text-xs text-slate-500 bg-slate-50 rounded-lg p-3">
          {Object.entries(item.score_breakdown).map(([k, v]) => (
            <div key={k} className="flex justify-between">
              <span>{k.replace(/_/g, " ")}</span>
              <span className="font-medium">{typeof v === "number" ? v.toFixed(2) : String(v)}</span>
            </div>
          ))}
        </div>
      )}

      <div className="flex gap-2 mt-3">
        <button
          className="btn-secondary text-xs py-1"
          disabled={!doctorId || feedbackGiven !== null}
          onClick={() => sendFeedback(true)}
        >
          {feedbackGiven === "more" ? "Thanks!" : "More like this"}
        </button>
        <button
          className="btn-secondary text-xs py-1"
          disabled={!doctorId || feedbackGiven !== null}
          onClick={() => sendFeedback(false)}
        >
          {feedbackGiven === "less" ? "Got it" : "Less like this"}
        </button>
      </div>
    </div>
  );
}
