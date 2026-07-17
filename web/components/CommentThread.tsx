"use client";

import { useState } from "react";
import { ArrowBigUp, MessageCircle, ChevronDown, ChevronUp, ShieldAlert, Send } from "lucide-react";
import type { CommentNode } from "@/lib/types";
import { useDoctor } from "@/lib/doctor-context";
import { useAddComment, useToggleCommentLike } from "@/lib/queries";
import { countAll } from "@/lib/comment-tree";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { cn, initials, avatarColor, avatarUrl, timeAgo } from "@/lib/utils";

const MAX_VISUAL_DEPTH = 5;

export default function CommentThread({
  node, postId, depth = 0,
}: { node: CommentNode; postId: string; depth?: number }) {
  const { doctorId } = useDoctor();
  const [replying, setReplying] = useState(false);
  const [replyText, setReplyText] = useState("");
  const [collapsed, setCollapsed] = useState(false);

  const addComment = useAddComment(postId, doctorId);
  const toggleLike = useToggleCommentLike(postId, doctorId);

  const hasReplies = node.children.length > 0;
  const totalDescendants = countAll(node.children);
  const indentDepth = Math.min(depth, MAX_VISUAL_DEPTH);

  const submitReply = () => {
    if (!replyText.trim() || !doctorId) return;
    addComment.mutate(
      { author_id: doctorId, body: replyText.trim(), parent_comment_id: node.id },
      { onSuccess: () => { setReplyText(""); setReplying(false); } }
    );
  };

  return (
    <div className={cn(indentDepth > 0 && "ml-4 pl-3 border-l border-border/70")}>
      <div className="py-2.5">
        <div className="flex items-start gap-2.5">
          <Avatar className="h-7 w-7 mt-0.5 shrink-0">
            <AvatarImage src={avatarUrl(node.author_avatar_seed || node.author_id)} alt={node.author_name || ""} />
            <AvatarFallback className={cn("text-white text-[10px]", avatarColor(node.author_avatar_seed || node.author_id))}>
              {initials(node.author_name || "??")}
            </AvatarFallback>
          </Avatar>
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-sm font-medium">{node.author_name}</span>
              <span className="text-xs text-muted-foreground">{timeAgo(node.created_at)}</span>
              {node.moderation_status !== "clear" && (
                <Badge variant="warning" className="gap-1">
                  <ShieldAlert className="h-3 w-3" /> Flagged
                </Badge>
              )}
            </div>
            <p className="text-sm text-foreground/90 mt-0.5 whitespace-pre-line">{node.body}</p>

            <div className="flex items-center gap-3 mt-1.5">
              <button
                onClick={() => doctorId && toggleLike.mutate(node.id)}
                disabled={!doctorId}
                className={cn(
                  "flex items-center gap-1 text-xs font-medium rounded-md px-1.5 py-0.5 transition-colors",
                  node.liked_by_me ? "text-primary bg-accent" : "text-muted-foreground hover:text-foreground hover:bg-accent/60"
                )}
              >
                <ArrowBigUp className={cn("h-3.5 w-3.5", node.liked_by_me && "fill-primary")} />
                {node.like_count > 0 ? node.like_count : "Like"}
              </button>
              <button
                onClick={() => setReplying((v) => !v)}
                disabled={!doctorId}
                className="flex items-center gap-1 text-xs font-medium text-muted-foreground hover:text-foreground rounded-md px-1.5 py-0.5 hover:bg-accent/60 transition-colors disabled:opacity-40"
              >
                <MessageCircle className="h-3.5 w-3.5" />
                Reply
              </button>
              {hasReplies && (
                <button
                  onClick={() => setCollapsed((v) => !v)}
                  className="flex items-center gap-1 text-xs font-medium text-muted-foreground hover:text-foreground rounded-md px-1.5 py-0.5 hover:bg-accent/60 transition-colors"
                >
                  {collapsed ? <ChevronDown className="h-3.5 w-3.5" /> : <ChevronUp className="h-3.5 w-3.5" />}
                  {collapsed ? `Show ${totalDescendants} ${totalDescendants === 1 ? "reply" : "replies"}` : "Hide"}
                </button>
              )}
            </div>

            {replying && (
              <div className="flex gap-2 mt-2">
                <Textarea
                  autoFocus
                  placeholder="Write a reply..."
                  className="min-h-[60px] text-sm"
                  maxLength={500}
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                />
                <Button size="sm" onClick={submitReply} disabled={!replyText.trim() || addComment.isPending}>
                  <Send className="h-3.5 w-3.5" />
                </Button>
              </div>
            )}
          </div>
        </div>
      </div>

      {hasReplies && !collapsed && (
        <div>
          {node.children.map((child) => (
            <CommentThread key={child.id} node={child} postId={postId} depth={depth + 1} />
          ))}
        </div>
      )}
    </div>
  );
}
