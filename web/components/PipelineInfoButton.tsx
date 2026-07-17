"use client";

import { Workflow } from "lucide-react";
import { usePipeline } from "@/lib/queries";
import PipelineDiagram from "@/components/PipelineDiagram";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogTrigger,
} from "@/components/ui/dialog";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { Skeleton } from "@/components/ui/skeleton";

/** Small icon button that opens a modal with the feature's pipeline diagram.
 * The diagram content is fetched from the backend (GET /pipelines) so it
 * always reflects the actual running system. Designed for live demos - click
 * the icon next to any screen title to pull up "how this works" in place. */
export default function PipelineInfoButton({ pipeline }: { pipeline: string }) {
  const { data: p } = usePipeline(pipeline);

  return (
    <Dialog>
      <Tooltip>
        <TooltipTrigger asChild>
          <DialogTrigger asChild>
            <button
              aria-label="How this works"
              className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-border bg-background text-muted-foreground hover:text-primary hover:border-primary/40 transition-colors shrink-0"
            >
              <Workflow className="h-4 w-4" />
            </button>
          </DialogTrigger>
        </TooltipTrigger>
        <TooltipContent>How this works</TooltipContent>
      </Tooltip>

      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Workflow className="h-4 w-4 text-primary" />
            {p?.title ?? "How this works"}
          </DialogTitle>
          {p && <DialogDescription>{p.blurb}</DialogDescription>}
        </DialogHeader>
        <div className="bg-secondary/30 rounded-lg border border-border p-4 mt-1">
          {p ? <PipelineDiagram code={p.code} /> : <Skeleton className="h-40 w-full" />}
        </div>
      </DialogContent>
    </Dialog>
  );
}
