"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { MessageCircle, Send } from "lucide-react";
import { usePost, useComments, useSummary, useAddComment, useRecordView } from "@/lib/queries";
import { useDoctor } from "@/lib/doctor-context";
import { buildCommentTree, countAll } from "@/lib/comment-tree";
import SummaryCard from "@/components/SummaryCard";
import CommentThread from "@/components/CommentThread";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { cn, initials, avatarColor, avatarUrl, coverImageUrl, timeAgo } from "@/lib/utils";

export default function PostDetailPage() {
  const params = useParams<{ postId: string }>();
  const postId = params.postId;
  const { doctorId } = useDoctor();

  const { data: post, isLoading: postLoading } = usePost(postId);
  const { data: comments, isLoading: commentsLoading } = useComments(postId, doctorId);
  const { data: summary, isLoading: summaryLoading } = useSummary(postId);
  const addComment = useAddComment(postId, doctorId);
  const recordView = useRecordView();

  const [newComment, setNewComment] = useState("");

  useEffect(() => {
    if (doctorId && postId) {
      recordView.mutate({ doctor_id: doctorId, content_type: "forum_post", content_id: postId, interaction_type: "view" });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [doctorId, postId]);

  const tree = comments ? buildCommentTree(comments) : [];
  const totalComments = comments ? countAll(tree) : 0;

  const handleAddComment = () => {
    if (!newComment.trim() || !doctorId) return;
    addComment.mutate(
      { author_id: doctorId, body: newComment.trim() },
      { onSuccess: () => setNewComment("") }
    );
  };

  if (postLoading || !post) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-40 w-full" />
        <Skeleton className="h-32 w-full" />
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <Card className="overflow-hidden">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={coverImageUrl(post.id, 800, 200)} alt="" className="w-full h-40 object-cover" />
        <div className="p-5">
        <div className="flex items-center gap-2 flex-wrap mb-3">
          {post.tags.map((t) => (
            <Badge key={t} variant="secondary">{t.replace(/_/g, " ")}</Badge>
          ))}
        </div>
        <h1 className="text-xl font-semibold tracking-tight">{post.title}</h1>
        <div className="flex items-center gap-2 mt-2">
          <Avatar className="h-6 w-6">
            <AvatarImage src={avatarUrl(post.author_id)} alt={post.author_name || ""} />
            <AvatarFallback className={cn("text-white text-[10px]", avatarColor(post.author_id))}>
              {initials(post.author_name || "??")}
            </AvatarFallback>
          </Avatar>
          <p className="text-sm text-muted-foreground">
            {post.author_name} · {timeAgo(post.created_at)}
          </p>
        </div>
        <p className="text-foreground/90 mt-4 whitespace-pre-line text-sm leading-relaxed">{post.body}</p>
        </div>
      </Card>

      <SummaryCard summary={summary ?? null} loading={summaryLoading} />

      <Card>
        <CardContent className="p-5">
          <h3 className="font-semibold text-sm flex items-center gap-1.5 mb-4">
            <MessageCircle className="h-4 w-4 text-muted-foreground" />
            Comments {totalComments > 0 && <span className="text-muted-foreground font-normal">({totalComments})</span>}
          </h3>

          <div className="flex gap-2 mb-5">
            <Textarea
              placeholder={doctorId ? "Add a comment..." : "Sign in to comment"}
              className="min-h-[70px] text-sm"
              maxLength={500}
              value={newComment}
              disabled={!doctorId}
              onChange={(e) => setNewComment(e.target.value)}
            />
            <Button onClick={handleAddComment} disabled={!doctorId || !newComment.trim() || addComment.isPending}>
              <Send className="h-4 w-4" />
            </Button>
          </div>

          {commentsLoading && (
            <div className="space-y-3">
              {Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-14 w-full" />)}
            </div>
          )}

          {!commentsLoading && tree.length === 0 && (
            <p className="text-sm text-muted-foreground py-4 text-center">No comments yet - be the first to weigh in.</p>
          )}

          <div className="divide-y divide-border/60">
            {tree.map((node) => (
              <CommentThread key={node.id} node={node} postId={postId} />
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
