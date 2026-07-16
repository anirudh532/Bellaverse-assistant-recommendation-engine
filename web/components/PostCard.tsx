import Link from "next/link";
import type { ForumPost } from "@/lib/types";

export default function PostCard({ post }: { post: ForumPost }) {
  return (
    <Link href={`/forum/${post.id}`} className="card block hover:border-brand-300 transition">
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-semibold text-slate-800">{post.title}</h3>
        {post.moderation_status !== "clear" && (
          <span className="badge bg-amber-100 text-amber-700 shrink-0">Flagged</span>
        )}
      </div>
      <p className="text-sm text-slate-500 mt-1 line-clamp-2">{post.body}</p>
      <div className="flex items-center gap-2 mt-3 flex-wrap">
        {post.tags.slice(0, 3).map((t) => (
          <span key={t} className="badge">{t.replace(/_/g, " ")}</span>
        ))}
        <span className="text-xs text-slate-400 ml-auto">
          {post.author_name} - {post.comment_count} comments
        </span>
      </div>
    </Link>
  );
}
