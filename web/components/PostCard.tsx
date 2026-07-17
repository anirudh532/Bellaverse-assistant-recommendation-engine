import Link from "next/link";
import { MessageCircle, ShieldAlert } from "lucide-react";
import type { ForumPost } from "@/lib/types";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { cn, initials, avatarColor, avatarUrl, coverImageUrl, timeAgo } from "@/lib/utils";

export default function PostCard({ post }: { post: ForumPost }) {
  return (
    <Link href={`/forum/${post.id}`} className="block">
      <Card className="overflow-hidden hover:border-primary/40 hover:shadow-md transition-all">
        <div className="flex gap-0">
          {/* Dynamic placeholder thumbnail, seeded per post so it's stable */}
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={coverImageUrl(post.id, 200, 200)}
            alt=""
            className="hidden sm:block w-28 h-full min-h-[7rem] object-cover shrink-0"
          />
          <div className="p-4 flex items-start gap-3 min-w-0 flex-1">
            <Avatar className="h-9 w-9 mt-0.5 shrink-0">
              <AvatarImage src={avatarUrl(post.author_id)} alt={post.author_name || ""} />
              <AvatarFallback className={cn("text-white text-xs", avatarColor(post.author_id))}>
                {initials(post.author_name || "??")}
              </AvatarFallback>
            </Avatar>
            <div className="min-w-0 flex-1">
              <div className="flex items-start justify-between gap-3">
                <h3 className="font-semibold text-sm leading-snug">{post.title}</h3>
                {post.moderation_status !== "clear" && (
                  <Badge variant="warning" className="shrink-0 gap-1">
                    <ShieldAlert className="h-3 w-3" /> Flagged
                  </Badge>
                )}
              </div>
              <p className="text-sm text-muted-foreground mt-1 line-clamp-2">{post.body}</p>
              <div className="flex items-center gap-2 mt-2.5 flex-wrap">
                {post.tags.slice(0, 3).map((t) => (
                  <Badge key={t} variant="secondary">{t.replace(/_/g, " ")}</Badge>
                ))}
                <span className="text-xs text-muted-foreground ml-auto flex items-center gap-3">
                  <span className="flex items-center gap-1">
                    <MessageCircle className="h-3.5 w-3.5" /> {post.comment_count}
                  </span>
                  <span>{post.author_name} · {timeAgo(post.created_at)}</span>
                </span>
              </div>
            </div>
          </div>
        </div>
      </Card>
    </Link>
  );
}
