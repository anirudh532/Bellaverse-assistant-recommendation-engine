"use client";

import { useState } from "react";
import Link from "next/link";
import { ThumbsUp, ThumbsDown, ChevronDown, ChevronUp, MessagesSquare, FileText, Stethoscope } from "lucide-react";
import { useDoctor } from "@/lib/doctor-context";
import { useSubmitFeedback } from "@/lib/queries";
import type { RecommendationItem } from "@/lib/types";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { cn, coverImageUrl } from "@/lib/utils";

const TYPE_META: Record<string, { label: string; icon: any }> = {
  forum_post: { label: "Forum Discussion", icon: MessagesSquare },
  article: { label: "Article", icon: FileText },
  clinical_case: { label: "Clinical Case", icon: Stethoscope },
};

export default function RecommendationCard({ item }: { item: RecommendationItem }) {
  const { doctorId } = useDoctor();
  const submitFeedback = useSubmitFeedback(doctorId);
  const [feedbackGiven, setFeedbackGiven] = useState<"more" | "less" | null>(null);
  const [showBreakdown, setShowBreakdown] = useState(false);

  const meta = TYPE_META[item.content_type] || { label: item.content_type, icon: FileText };
  const Icon = meta.icon;

  const sendFeedback = (positive: boolean) => {
    if (!doctorId) return;
    submitFeedback.mutate({
      doctor_id: doctorId,
      content_type: item.content_type,
      content_id: item.content_id,
      feedback: positive ? "more_like_this" : "less_like_this",
    });
    setFeedbackGiven(positive ? "more" : "less");
  };

  const hrefByType: Record<string, string> = {
    forum_post: `/forum/${item.content_id}`,
    article: `/articles/${item.content_id}`,
    clinical_case: `/cases/${item.content_id}`,
  };
  const href = hrefByType[item.content_type] ?? null;
  // Cover image only for editorial content (articles / clinical cases) -
  // forum discussions read better as a plain text card.
  const showCover = item.content_type === "article" || item.content_type === "clinical_case";

  return (
    <Card className="hover:shadow-md transition-shadow overflow-hidden">
      {showCover && (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={coverImageUrl(item.content_id, 600, 160)} alt="" className="w-full h-28 object-cover" />
      )}
      <CardContent className="p-4">
        <div className="flex items-center justify-between mb-2">
          <Badge variant="accent" className="gap-1">
            <Icon className="h-3 w-3" /> {meta.label}
          </Badge>
          <span className="text-xs font-medium text-muted-foreground">
            {(item.final_score * 100).toFixed(0)}% match
          </span>
        </div>

        {href ? (
          <Link href={href} className="hover:text-primary transition-colors">
            <h3 className="font-semibold text-sm leading-snug">{item.title}</h3>
          </Link>
        ) : (
          <h3 className="font-semibold text-sm leading-snug">{item.title}</h3>
        )}
        <p className="text-sm text-muted-foreground mt-1.5 line-clamp-2">{item.snippet}</p>

        <div className="flex items-center gap-1.5 flex-wrap mt-2.5">
          {item.tags.slice(0, 3).map((t) => (
            <Badge key={t} variant="secondary">{t.replace(/_/g, " ")}</Badge>
          ))}
        </div>

        <p className="text-xs text-muted-foreground italic mt-3">{item.explanation}</p>

        <button
          className="text-xs text-primary font-medium mt-1.5 flex items-center gap-1 hover:underline"
          onClick={() => setShowBreakdown((v) => !v)}
        >
          {showBreakdown ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
          Why recommended?
        </button>

        {showBreakdown && (
          <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-1 text-xs text-muted-foreground bg-secondary/60 rounded-lg p-3">
            {Object.entries(item.score_breakdown).map(([k, v]) => (
              <div key={k} className="flex justify-between">
                <span>{k.replace(/_/g, " ")}</span>
                <span className="font-medium text-foreground">{typeof v === "number" ? v.toFixed(2) : String(v)}</span>
              </div>
            ))}
          </div>
        )}

        <div className="flex gap-2 mt-3.5">
          <Button
            variant="outline"
            size="sm"
            className={cn("flex-1", feedbackGiven === "more" && "border-success text-success")}
            disabled={!doctorId || feedbackGiven !== null}
            onClick={() => sendFeedback(true)}
          >
            <ThumbsUp className="h-3.5 w-3.5" />
            {feedbackGiven === "more" ? "Thanks!" : "More like this"}
          </Button>
          <Button
            variant="outline"
            size="sm"
            className={cn("flex-1", feedbackGiven === "less" && "border-destructive text-destructive")}
            disabled={!doctorId || feedbackGiven !== null}
            onClick={() => sendFeedback(false)}
          >
            <ThumbsDown className="h-3.5 w-3.5" />
            {feedbackGiven === "less" ? "Got it" : "Less like this"}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
