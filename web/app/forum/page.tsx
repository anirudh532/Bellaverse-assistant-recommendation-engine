"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { ForumPost } from "@/lib/types";
import PostCard from "@/components/PostCard";

export default function ForumListPage() {
  const [posts, setPosts] = useState<ForumPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listPosts()
      .then(setPosts)
      .catch((e) => setError(String(e)))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold text-slate-900">Forum</h1>

      {loading && <p className="text-slate-500 text-sm">Loading discussions...</p>}
      {error && (
        <p className="text-sm text-red-500">
          Couldn't load posts ({error}). Have you seeded the database yet?
        </p>
      )}
      {!loading && !error && posts.length === 0 && (
        <p className="text-sm text-slate-500">No forum posts yet - seed the database from the Home page.</p>
      )}

      <div className="space-y-3">
        {posts.map((p) => (
          <PostCard key={p.id} post={p} />
        ))}
      </div>
    </div>
  );
}
