"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { ForumPost, PostAnalytics, ModerationFlag } from "@/lib/types";

export default function AdminPage() {
  const [posts, setPosts] = useState<ForumPost[]>([]);
  const [selectedPostId, setSelectedPostId] = useState<string>("");
  const [analytics, setAnalytics] = useState<PostAnalytics | null>(null);
  const [queue, setQueue] = useState<ModerationFlag[]>([]);

  useEffect(() => {
    api.listPosts().then((list) => {
      setPosts(list);
      if (list.length) setSelectedPostId(list[0].id);
    }).catch(() => {});
    refreshQueue();
  }, []);

  useEffect(() => {
    if (!selectedPostId) return;
    api.getPostAnalytics(selectedPostId).then(setAnalytics).catch(() => setAnalytics(null));
  }, [selectedPostId]);

  const refreshQueue = () => {
    api.getModerationQueue().then(setQueue).catch(() => {});
  };

  const resolve = async (flagId: string) => {
    await api.resolveFlag(flagId);
    refreshQueue();
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Admin</h1>
        <p className="text-sm text-slate-500">Per-post analytics and the human moderation review queue.</p>
      </div>

      <section className="card space-y-3">
        <h2 className="font-semibold text-slate-800">Post Analytics</h2>
        <select
          className="border border-slate-300 rounded-lg px-3 py-2 text-sm w-full"
          value={selectedPostId}
          onChange={(e) => setSelectedPostId(e.target.value)}
        >
          {posts.map((p) => (
            <option key={p.id} value={p.id}>{p.title}</option>
          ))}
        </select>

        {analytics && (
          <div className="grid grid-cols-3 sm:grid-cols-6 gap-3 mt-2">
            {[
              ["Views", analytics.view_count],
              ["Likes", analytics.like_count],
              ["Saves", analytics.save_count],
              ["Comments", analytics.comment_count],
              ["Recommended", analytics.recommended_count],
              ["Avg Score", analytics.avg_recommendation_score],
            ].map(([label, value]) => (
              <div key={label as string} className="text-center bg-slate-50 rounded-lg py-3">
                <div className="text-lg font-semibold text-slate-800">{value}</div>
                <div className="text-xs text-slate-500">{label}</div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="card space-y-3">
        <h2 className="font-semibold text-slate-800">Moderation Queue ({queue.length})</h2>
        <p className="text-xs text-slate-400">
          Flagged content is down-ranked automatically but never auto-removed - review and clear here.
        </p>
        <div className="space-y-2">
          {queue.map((f) => (
            <div key={f.id} className="flex items-center justify-between border-b border-slate-100 pb-2">
              <div>
                <p className="text-sm text-slate-700">{f.reason}</p>
                <p className="text-xs text-slate-400">
                  {f.content_type} - toxicity {f.toxicity_score.toFixed(2)} - {new Date(f.created_at).toLocaleString()}
                </p>
              </div>
              <button className="btn-secondary text-xs py-1" onClick={() => resolve(f.id)}>
                Mark Reviewed
              </button>
            </div>
          ))}
          {queue.length === 0 && <p className="text-sm text-slate-400">Queue is empty.</p>}
        </div>
      </section>
    </div>
  );
}
