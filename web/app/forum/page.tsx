"use client";

import { useState } from "react";
import { MessagesSquare } from "lucide-react";
import { usePosts, useSpecialties } from "@/lib/queries";
import PostCard from "@/components/PostCard";
import NewPostDialog from "@/components/NewPostDialog";
import PageHeader from "@/components/PageHeader";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";

export default function ForumListPage() {
  const [specialtyId, setSpecialtyId] = useState<string | undefined>(undefined);
  const { data: posts, isLoading, isError } = usePosts(specialtyId);
  const { data: specialties } = useSpecialties();

  return (
    <div className="space-y-4">
      <PageHeader
        title="Forum"
        icon={MessagesSquare}
        pipeline="forum"
        description="Community discussions, summarized and analyzed by the Forum Assistant."
        actions={<NewPostDialog />}
      />

      {specialties && specialties.length > 0 && (
        <div className="flex items-center gap-2 flex-wrap">
          <button onClick={() => setSpecialtyId(undefined)}>
            <Badge variant={!specialtyId ? "default" : "outline"} className="cursor-pointer">All</Badge>
          </button>
          {specialties.map((s) => (
            <button key={s.id} onClick={() => setSpecialtyId(s.id)}>
              <Badge variant={specialtyId === s.id ? "default" : "outline"} className="cursor-pointer">
                {s.name}
              </Badge>
            </button>
          ))}
        </div>
      )}

      {isLoading && (
        <div className="space-y-3">
          {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-24 w-full" />)}
        </div>
      )}

      {isError && (
        <Card className="p-6 text-sm text-muted-foreground text-center">
          Couldn't load posts. Have you seeded the database yet?
        </Card>
      )}

      {!isLoading && !isError && posts?.length === 0 && (
        <Card className="p-8 text-sm text-muted-foreground text-center">
          No forum posts yet - seed the database from the Dashboard.
        </Card>
      )}

      <div className="space-y-3">
        {posts?.map((p) => <PostCard key={p.id} post={p} />)}
      </div>
    </div>
  );
}
