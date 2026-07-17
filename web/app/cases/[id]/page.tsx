"use client";

import { useEffect } from "react";
import { useParams } from "next/navigation";
import { Stethoscope, CheckCircle2 } from "lucide-react";
import { useClinicalCase, useRecordView } from "@/lib/queries";
import { useDoctor } from "@/lib/doctor-context";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { coverImageUrl } from "@/lib/utils";

export default function ClinicalCaseDetailPage() {
  const params = useParams<{ id: string }>();
  const { doctorId } = useDoctor();
  const { data: clinicalCase, isLoading, isError } = useClinicalCase(params.id);
  const recordView = useRecordView();

  useEffect(() => {
    if (doctorId && params.id) {
      recordView.mutate({ doctor_id: doctorId, content_type: "clinical_case", content_id: params.id, interaction_type: "view" });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [doctorId, params.id]);

  if (isLoading) {
    return (
      <div className="space-y-3">
        <Skeleton className="h-6 w-2/3" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  if (isError || !clinicalCase) {
    return <Card className="p-6 text-sm text-muted-foreground text-center">Clinical case not found.</Card>;
  }

  return (
    <Card className="overflow-hidden">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={coverImageUrl(clinicalCase.id, 800, 240)}
        alt=""
        className="w-full h-44 object-cover"
      />
      <div className="p-5">
      <Badge variant="accent" className="gap-1 mb-3">
        <Stethoscope className="h-3 w-3" /> Clinical Case
      </Badge>
      <h1 className="text-xl font-semibold tracking-tight">{clinicalCase.title}</h1>
      <p className="text-xs text-muted-foreground mt-1">
        {new Date(clinicalCase.published_at).toLocaleDateString()}
      </p>
      <div className="flex items-center gap-2 flex-wrap mt-3">
        {clinicalCase.tags.map((t) => <Badge key={t} variant="secondary">{t.replace(/_/g, " ")}</Badge>)}
      </div>
      <p className="text-sm text-foreground/90 mt-4 whitespace-pre-line leading-relaxed">{clinicalCase.description}</p>

      {clinicalCase.outcome_summary && (
        <div className="mt-4 bg-success/10 rounded-lg p-3.5 flex gap-2">
          <CheckCircle2 className="h-4 w-4 text-success shrink-0 mt-0.5" />
          <div>
            <p className="text-xs font-semibold text-success uppercase tracking-wide">Outcome</p>
            <p className="text-sm text-foreground/90 mt-0.5">{clinicalCase.outcome_summary}</p>
          </div>
        </div>
      )}
      </div>
    </Card>
  );
}
