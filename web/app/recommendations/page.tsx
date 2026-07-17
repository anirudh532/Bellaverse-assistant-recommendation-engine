"use client";

import { Sparkles, RefreshCw } from "lucide-react";
import { useFeed, useFeedStatus } from "@/lib/queries";
import { useDoctor } from "@/lib/doctor-context";
import RecommendationCard from "@/components/RecommendationCard";
import PageHeader from "@/components/PageHeader";
import { Skeleton } from "@/components/ui/skeleton";
import { Card } from "@/components/ui/card";

export default function RecommendationsPage() {
  const { doctorId } = useDoctor();
  const { data: items, isLoading, isError } = useFeed(doctorId);
  const { data: status } = useFeedStatus(doctorId);

  const recomputing = status?.status === "stale" || status?.status === "pending";

  return (
    <div className="space-y-4">
      <PageHeader
        title="For You"
        icon={Sparkles}
        pipeline="recommendations"
        description="Pre-computed by a background worker whenever your profile or activity changes (real recsys pattern) - a rules + ML-blended engine, no LLM in the loop."
      />

      {recomputing && (
        <Card className="p-3 flex items-center gap-2 text-sm text-primary bg-accent/40 border-accent animate-in">
          <RefreshCw className="h-4 w-4 animate-spin" />
          Personalizing your feed in the background…
        </Card>
      )}

      {isLoading && (
        <div className="grid sm:grid-cols-2 gap-4">
          {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-48 w-full" />)}
        </div>
      )}

      {isError && (
        <Card className="p-6 text-sm text-muted-foreground text-center">
          Couldn't load recommendations.
        </Card>
      )}

      {!isLoading && items?.length === 0 && !isError && (
        <Card className="p-8 text-sm text-muted-foreground text-center">
          No recommendations yet - seed the database from the Dashboard.
        </Card>
      )}

      <div className="grid sm:grid-cols-2 gap-4">
        {items?.map((item) => (
          <RecommendationCard key={`${item.content_type}-${item.content_id}`} item={item} />
        ))}
      </div>
    </div>
  );
}
