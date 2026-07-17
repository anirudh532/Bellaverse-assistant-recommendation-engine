"use client";

import { useEffect } from "react";
import { useParams } from "next/navigation";
import { FileText } from "lucide-react";
import { useArticle, useRecordView } from "@/lib/queries";
import { useDoctor } from "@/lib/doctor-context";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { coverImageUrl } from "@/lib/utils";

export default function ArticleDetailPage() {
  const params = useParams<{ id: string }>();
  const { doctorId } = useDoctor();
  const { data: article, isLoading, isError } = useArticle(params.id);
  const recordView = useRecordView();

  useEffect(() => {
    if (doctorId && params.id) {
      recordView.mutate({ doctor_id: doctorId, content_type: "article", content_id: params.id, interaction_type: "view" });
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

  if (isError || !article) {
    return <Card className="p-6 text-sm text-muted-foreground text-center">Article not found.</Card>;
  }

  return (
    <Card className="overflow-hidden">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={coverImageUrl(article.id, 800, 240)}
        alt=""
        className="w-full h-44 object-cover"
      />
      <div className="p-5">
      <Badge variant="accent" className="gap-1 mb-3">
        <FileText className="h-3 w-3" /> Article
      </Badge>
      <h1 className="text-xl font-semibold tracking-tight">{article.title}</h1>
      <p className="text-xs text-muted-foreground mt-1">
        {article.source} · {new Date(article.published_at).toLocaleDateString()}
      </p>
      <div className="flex items-center gap-2 flex-wrap mt-3">
        {article.tags.map((t) => <Badge key={t} variant="secondary">{t.replace(/_/g, " ")}</Badge>)}
      </div>
      <p className="text-sm text-foreground/90 mt-4 whitespace-pre-line leading-relaxed">{article.body}</p>
      </div>
    </Card>
  );
}
