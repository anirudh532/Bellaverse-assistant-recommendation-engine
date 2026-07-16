"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api";
import { useDoctor } from "@/lib/doctor-context";
import type { ForumPost, Comment, ForumSummary } from "@/lib/types";
import SummaryCard from "@/components/SummaryCard";

export default function PostDetailPage() {
  const params = useParams<{ postId: string }>();
  const postId = params.postId;
  const { doctorId } = useDoctor();

  const [post, setPost] = useState<ForumPost | null>(null);
  const [comments, setComments] = useState<Comment[]>([]);
  const [summary, setSummary] = useState<ForumSummary | null>(null);
  const [summaryLoading, setSummaryLoading] = useState(true);
  const [newComment, setNewComment] = useState("");
  const [posting, setPosting] = useState(false);

  const load = () => {
    api.getPost(postId).then(setPost).catch(() => {});
    api.listComments(postId).then(setComments).catch(() => {});
  };

  useEffect(() => {
    load();
    setSummaryLoading(true);
    api.getSummary(postId).then(setSummary).catch(() => setSummary(null)).finally(() => setSummaryLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [postId]);

  const handleAddComment = async () => {
    if (!newComment.trim() || !doctorId) return;
    setPosting(true);
    try {
      await api.addComment(postId, { author_id: doctorId, body: newComment.trim() });
      setNewComment("");
      load();
    } finally {
      setPosting(false);
    }
  };

  if (!post) return <p className="text-sm text-slate-500">Loading...</p>;

  return (
    <div className="space-y-5">
      <div className="card">
        <div className="flex items-center gap-2 flex-wrap mb-2">
          {post.tags.map((t) => (
            <span key={t} className="badge">{t.replace(/_/g, " ")}</span>
          ))}
        </div>
        <h1 className="text-xl font-semibold text-slate-900">{post.title}</h1>
        <p className="text-sm text-slate-400 mt-1">by {post.author_name}</p>
        <p className="text-slate-700 mt-3 whitespace-pre-line">{post.body}</p>
      </div>

      <SummaryCard summary={summary} loading={summaryLoading} />

      <div className="card">
        <h3 className="font-semibold text-slate-800 mb-3">Comments ({comments.length})</h3>
        <div className="space-y-3">
          {comments.map((c) => (
            <div key={c.id} className="border-b border-slate-100 pb-3 last:border-0">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-slate-700">{c.author_name}</span>
                {c.moderation_status !== "clear" && (
                  <span className="badge bg-amber-100 text-amber-700">Flagged</span>
                )}
              </div>
              <p className="text-sm text-slate-600 mt-1">{c.body}</p>
            </div>
          ))}
          {comments.length === 0 && <p className="text-sm text-slate-400">No comments yet.</p>}
        </div>

        <div className="mt-4 flex gap-2">
          <input
            className="flex-1 border border-slate-300 rounded-lg px-3 py-2 text-sm"
            placeholder={doctorId ? "Add a comment..." : "Select a doctor from the nav to comment"}
            value={newComment}
            disabled={!doctorId}
            onChange={(e) => setNewComment(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleAddComment()}
          />
          <button className="btn-primary" onClick={handleAddComment} disabled={!doctorId || posting}>
            Post
          </button>
        </div>
      </div>
    </div>
  );
}
