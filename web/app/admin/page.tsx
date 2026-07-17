"use client";

import { useEffect, useState } from "react";
import { ShieldCheck, BarChart3, Flag } from "lucide-react";
import { usePosts, usePostAnalytics, useModerationQueue, useResolveFlag } from "@/lib/queries";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import PageHeader from "@/components/PageHeader";

export default function AdminPage() {
  const { data: posts } = usePosts();
  const [selectedPostId, setSelectedPostId] = useState<string>("");

  useEffect(() => {
    if (posts && posts.length && !selectedPostId) setSelectedPostId(posts[0].id);
  }, [posts, selectedPostId]);

  const { data: analytics, isLoading: analyticsLoading } = usePostAnalytics(selectedPostId || null);
  const { data: queue, isLoading: queueLoading } = useModerationQueue();
  const resolveFlag = useResolveFlag();

  return (
    <div className="space-y-5">
      <PageHeader
        title="Admin"
        icon={ShieldCheck}
        pipeline="admin"
        description="Per-post analytics and the human moderation review queue."
      />

      <Tabs defaultValue="analytics">
        <TabsList>
          <TabsTrigger value="analytics" className="gap-1.5">
            <BarChart3 className="h-3.5 w-3.5" /> Analytics
          </TabsTrigger>
          <TabsTrigger value="moderation" className="gap-1.5">
            <Flag className="h-3.5 w-3.5" />
            Moderation
            {queue && queue.length > 0 && (
              <Badge variant="warning" className="ml-1 px-1.5 py-0 text-[10px]">{queue.length}</Badge>
            )}
          </TabsTrigger>
        </TabsList>

        <TabsContent value="analytics">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Post Analytics</CardTitle>
              <CardDescription>Select a post to see engagement + recommendation performance.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <select
                className="w-full h-9 rounded-lg border border-input bg-background px-3 text-sm"
                value={selectedPostId}
                onChange={(e) => setSelectedPostId(e.target.value)}
              >
                {posts?.map((p) => <option key={p.id} value={p.id}>{p.title}</option>)}
              </select>

              {analyticsLoading && <Skeleton className="h-20 w-full" />}

              {analytics && (
                <div className="grid grid-cols-3 sm:grid-cols-6 gap-3">
                  {[
                    ["Views", analytics.view_count],
                    ["Likes", analytics.like_count],
                    ["Saves", analytics.save_count],
                    ["Comments", analytics.comment_count],
                    ["Recommended", analytics.recommended_count],
                    ["Avg Score", analytics.avg_recommendation_score],
                  ].map(([label, value]) => (
                    <div key={label as string} className="text-center bg-secondary/60 rounded-lg py-3">
                      <div className="text-lg font-semibold">{value}</div>
                      <div className="text-xs text-muted-foreground mt-0.5">{label}</div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="moderation">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Moderation Queue</CardTitle>
              <CardDescription>
                Flagged content is down-ranked automatically but never auto-removed - review and clear here.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-2">
              {queueLoading && <Skeleton className="h-16 w-full" />}
              {!queueLoading && queue?.length === 0 && (
                <p className="text-sm text-muted-foreground py-4 text-center">Queue is empty.</p>
              )}
              {queue?.map((f) => (
                <div key={f.id} className="flex items-center justify-between gap-3 border-b border-border/60 last:border-0 py-2.5">
                  <div className="min-w-0">
                    <p className="text-sm">{f.reason}</p>
                    <p className="text-xs text-muted-foreground mt-0.5">
                      {f.content_type} · toxicity {f.toxicity_score.toFixed(2)} · {new Date(f.created_at).toLocaleString()}
                    </p>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => resolveFlag.mutate(f.id)} disabled={resolveFlag.isPending}>
                    Mark Reviewed
                  </Button>
                </div>
              ))}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
