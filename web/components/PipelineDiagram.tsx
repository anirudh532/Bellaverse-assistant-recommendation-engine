"use client";

import { useEffect, useRef, useState } from "react";
import { Skeleton } from "@/components/ui/skeleton";

let mermaidIdCounter = 0;

/** Renders a Mermaid diagram from a code string, client-side only.
 * Mermaid is dynamically imported so it never runs during SSR and never
 * bloats the initial bundle - it only loads when a diagram actually mounts. */
export default function PipelineDiagram({ code }: { code: string }) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;

    (async () => {
      try {
        const mermaid = (await import("mermaid")).default;
        mermaid.initialize({
          startOnLoad: false,
          theme: "neutral",
          securityLevel: "strict",
          fontFamily: "inherit",
          flowchart: { curve: "basis", useMaxWidth: true },
        });
        const id = `pipeline-${++mermaidIdCounter}`;
        const { svg } = await mermaid.render(id, code);
        if (!cancelled && containerRef.current) {
          containerRef.current.innerHTML = svg;
          setLoading(false);
        }
      } catch (e) {
        if (!cancelled) {
          setError(true);
          setLoading(false);
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [code]);

  if (error) {
    return (
      <pre className="text-xs bg-secondary/60 rounded-lg p-3 overflow-x-auto text-muted-foreground">
        {code}
      </pre>
    );
  }

  return (
    <div className="overflow-x-auto">
      {loading && <Skeleton className="h-40 w-full" />}
      <div ref={containerRef} className="[&_svg]:mx-auto [&_svg]:max-w-full" />
    </div>
  );
}
