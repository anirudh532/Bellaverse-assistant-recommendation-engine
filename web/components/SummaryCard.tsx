import { Sparkles, Users, GitBranch } from "lucide-react";
import type { ForumSummary } from "@/lib/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";

export default function SummaryCard({ summary, loading }: { summary: ForumSummary | null; loading: boolean }) {
  if (loading) {
    return (
      <Card className="bg-accent/40 border-accent">
        <CardContent className="p-5 space-y-2">
          <div className="flex items-center gap-2 text-sm text-primary font-medium">
            <Sparkles className="h-4 w-4 animate-pulse" />
            Generating AI summary...
          </div>
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-2/3" />
        </CardContent>
      </Card>
    );
  }

  if (!summary) return null;

  return (
    <Card className="bg-accent/40 border-accent">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm flex items-center gap-2 text-accent-foreground">
          <Sparkles className="h-4 w-4" />
          Forum Assistant Summary
        </CardTitle>
        <Badge variant="outline" className="bg-background">
          {summary.is_llm_generated ? summary.model_used || "LLM" : "extractive (no API key)"}
        </Badge>
      </CardHeader>
      <CardContent className="space-y-4 pt-0">
        <p className="text-sm text-foreground/90">{summary.summary_text}</p>

        {summary.key_takeaways?.length > 0 && (
          <div>
            <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-1.5">
              Key Takeaways
            </h4>
            <ul className="space-y-1">
              {summary.key_takeaways.map((t, i) => (
                <li key={i} className="text-sm text-foreground/90 flex gap-2">
                  <span className="text-primary">•</span>
                  <span>{t}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {summary.consensus && (
          <div>
            <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-1.5 flex items-center gap-1.5">
              <Users className="h-3.5 w-3.5" /> Community Consensus
            </h4>
            <p className="text-sm text-foreground/90">{summary.consensus}</p>
          </div>
        )}

        {summary.differing_viewpoints?.length > 0 && (
          <div>
            <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-1.5 flex items-center gap-1.5">
              <GitBranch className="h-3.5 w-3.5" /> Differing Viewpoints
            </h4>
            <ul className="space-y-1.5">
              {summary.differing_viewpoints.map((v, i) => (
                <li key={i} className="text-sm text-foreground/90 flex justify-between gap-3 bg-background/60 rounded-md px-2.5 py-1.5">
                  <span>{v.viewpoint}</span>
                  {v.supporters > 0 && (
                    <span className="text-xs text-muted-foreground shrink-0">~{v.supporters} supporters</span>
                  )}
                </li>
              ))}
            </ul>
          </div>
        )}

        <p className="text-xs text-muted-foreground pt-1">
          Based on {summary.comment_count_at_generation} comments · generated {new Date(summary.generated_at).toLocaleString()}
        </p>
      </CardContent>
    </Card>
  );
}
