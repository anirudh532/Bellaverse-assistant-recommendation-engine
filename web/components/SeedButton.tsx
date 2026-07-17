"use client";

import { useEffect, useState } from "react";
import { DatabaseZap, CheckCircle2, AlertCircle } from "lucide-react";
import { useSeedStatus, useRunSeed } from "@/lib/queries";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";

export default function SeedButton() {
  const [pollWhileRunning, setPollWhileRunning] = useState(false);
  const { data: status } = useSeedStatus(pollWhileRunning);
  const runSeed = useRunSeed();

  const running = status?.running ?? false;

  useEffect(() => {
    if (running && !pollWhileRunning) setPollWhileRunning(true);
    if (!running && pollWhileRunning && (status?.done || status?.error)) setPollWhileRunning(false);
  }, [running, pollWhileRunning, status?.done, status?.error]);

  const handleSeed = () => {
    setPollWhileRunning(true);
    runSeed.mutate();
  };

  return (
    <Card className="border-dashed">
      <CardHeader className="flex flex-row items-start justify-between gap-4 space-y-0">
        <div className="flex gap-3">
          <div className="h-9 w-9 rounded-lg bg-accent text-accent-foreground flex items-center justify-center shrink-0">
            <DatabaseZap className="h-4 w-4" />
          </div>
          <div>
            <CardTitle className="text-base">Demo Data</CardTitle>
            <CardDescription>
              Populate doctors, forum threads (with replies + likes), articles, clinical cases, and
              train the recommendation ranker. Capped to keep API costs predictable.
            </CardDescription>
          </div>
        </div>
        <Button onClick={handleSeed} disabled={running || runSeed.isPending} size="sm">
          {running ? "Seeding..." : "Seed Database"}
        </Button>
      </CardHeader>

      {status && (status.running || status.done || status.error) && (
        <CardContent className="pt-0">
          <Progress value={status.error ? 100 : status.percent} className={status.error ? "[&>div]:bg-destructive" : ""} />
          <div className="flex items-center gap-1.5 mt-2 text-xs text-muted-foreground">
            {status.error ? (
              <>
                <AlertCircle className="h-3.5 w-3.5 text-destructive" />
                <span className="text-destructive">Failed: {status.error}</span>
              </>
            ) : status.done ? (
              <>
                <CheckCircle2 className="h-3.5 w-3.5 text-success" />
                <span>{status.detail}</span>
              </>
            ) : (
              <span>
                {status.step} ({status.percent}%) {status.detail}
              </span>
            )}
          </div>
        </CardContent>
      )}
    </Card>
  );
}
