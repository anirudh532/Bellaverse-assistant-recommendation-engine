import type { ForumSummary } from "@/lib/types";

export default function SummaryCard({ summary, loading }: { summary: ForumSummary | null; loading: boolean }) {
  if (loading) {
    return (
      <div className="card bg-brand-50 border-brand-100">
        <p className="text-sm text-brand-700">Generating AI summary...</p>
      </div>
    );
  }

  if (!summary) return null;

  return (
    <div className="card bg-brand-50 border-brand-100 space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-brand-800 flex items-center gap-2">
          Forum Assistant Summary
        </h3>
        <span className="badge bg-white text-brand-600">
          {summary.is_llm_generated ? summary.model_used || "LLM" : "extractive (no API key)"}
        </span>
      </div>

      <p className="text-sm text-slate-700">{summary.summary_text}</p>

      {summary.key_takeaways?.length > 0 && (
        <div>
          <h4 className="text-xs font-semibold text-brand-700 uppercase tracking-wide mb-1">Key Takeaways</h4>
          <ul className="list-disc list-inside text-sm text-slate-700 space-y-0.5">
            {summary.key_takeaways.map((t, i) => (
              <li key={i}>{t}</li>
            ))}
          </ul>
        </div>
      )}

      {summary.consensus && (
        <div>
          <h4 className="text-xs font-semibold text-brand-700 uppercase tracking-wide mb-1">Community Consensus</h4>
          <p className="text-sm text-slate-700">{summary.consensus}</p>
        </div>
      )}

      {summary.differing_viewpoints?.length > 0 && (
        <div>
          <h4 className="text-xs font-semibold text-brand-700 uppercase tracking-wide mb-1">Differing Viewpoints</h4>
          <ul className="text-sm text-slate-700 space-y-1">
            {summary.differing_viewpoints.map((v, i) => (
              <li key={i} className="flex justify-between gap-2">
                <span>{v.viewpoint}</span>
                {v.supporters > 0 && <span className="text-xs text-slate-400 shrink-0">~{v.supporters} supporters</span>}
              </li>
            ))}
          </ul>
        </div>
      )}

      <p className="text-xs text-slate-400">
        Based on {summary.comment_count_at_generation} comments - generated {new Date(summary.generated_at).toLocaleString()}
      </p>
    </div>
  );
}
