"use client";

import Link from "next/link";
import {
  MessagesSquare, Sparkles, ShieldCheck, Users, TrendingUp,
  ArrowRight, FileText, Stethoscope, LayoutDashboard,
} from "lucide-react";
import { useDoctors, usePosts, useFeed, useSpecialties } from "@/lib/queries";
import { useDoctor } from "@/lib/doctor-context";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import SeedButton from "@/components/SeedButton";
import PageHeader from "@/components/PageHeader";
import { timeAgo } from "@/lib/utils";

function StatCard({
  icon: Icon, label, value, loading,
}: { icon: any; label: string; value: number | string; loading: boolean }) {
  return (
    <Card>
      <CardContent className="p-4 flex items-center gap-3">
        <div className="h-10 w-10 rounded-lg bg-accent text-accent-foreground flex items-center justify-center shrink-0">
          <Icon className="h-5 w-5" />
        </div>
        <div>
          {loading ? <Skeleton className="h-6 w-10" /> : <p className="text-xl font-semibold leading-none">{value}</p>}
          <p className="text-xs text-muted-foreground mt-1">{label}</p>
        </div>
      </CardContent>
    </Card>
  );
}

const QUICK_LINKS = [
  { href: "/forum", label: "Forum", icon: MessagesSquare, description: "Browse discussions, read AI summaries and community consensus." },
  { href: "/recommendations", label: "For You", icon: Sparkles, description: "Your personalized feed with explainability and feedback." },
  { href: "/admin", label: "Admin", icon: ShieldCheck, description: "Per-post analytics and the moderation review queue." },
];

export default function HomePage() {
  const { doctorId } = useDoctor();
  const { data: doctors, isLoading: doctorsLoading } = useDoctors();
  const { data: posts, isLoading: postsLoading } = usePosts();
  const { data: feed, isLoading: feedLoading } = useFeed(doctorId, 3);
  const { data: specialties, isLoading: specialtiesLoading } = useSpecialties();

  const recentPosts = posts?.slice(0, 4) ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Dashboard"
        icon={LayoutDashboard}
        pipeline="dashboard"
        description="Forum Assistant summarization + a rules/ML-blended recommendation engine for aesthetic-clinic doctors."
      />

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <StatCard icon={Users} label="Doctors" value={doctors?.length ?? 0} loading={doctorsLoading} />
        <StatCard icon={MessagesSquare} label="Forum Posts" value={posts?.length ?? 0} loading={postsLoading} />
        <StatCard
          icon={TrendingUp}
          label="Recommended for you"
          value={feed?.length ?? 0}
          loading={feedLoading && !!doctorId}
        />
        <StatCard icon={Stethoscope} label="Specialties" value={specialties?.length ?? 0} loading={specialtiesLoading} />
      </div>

      <SeedButton />

      <div className="grid sm:grid-cols-3 gap-4">
        {QUICK_LINKS.map((link) => {
          const Icon = link.icon;
          return (
            <Link key={link.href} href={link.href}>
              <Card className="h-full hover:border-primary/40 hover:shadow-md transition-all">
                <CardHeader className="pb-3">
                  <div className="h-9 w-9 rounded-lg bg-accent text-accent-foreground flex items-center justify-center mb-1">
                    <Icon className="h-4 w-4" />
                  </div>
                  <CardTitle className="text-base flex items-center justify-between">
                    {link.label}
                    <ArrowRight className="h-4 w-4 text-muted-foreground" />
                  </CardTitle>
                  <CardDescription>{link.description}</CardDescription>
                </CardHeader>
              </Card>
            </Link>
          );
        })}
      </div>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base flex items-center gap-2">
            <FileText className="h-4 w-4 text-muted-foreground" />
            Recent Discussions
          </CardTitle>
          <CardDescription>Latest activity across the forum.</CardDescription>
        </CardHeader>
        <CardContent className="pt-0 space-y-1">
          {postsLoading &&
            Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-12 w-full mb-2" />)}
          {!postsLoading && recentPosts.length === 0 && (
            <p className="text-sm text-muted-foreground py-2">No posts yet - seed the database to get started.</p>
          )}
          {recentPosts.map((p) => (
            <Link
              key={p.id}
              href={`/forum/${p.id}`}
              className="flex items-center justify-between gap-3 py-2.5 border-b last:border-0 border-border/60 hover:bg-accent/40 -mx-2 px-2 rounded-md transition-colors"
            >
              <div className="min-w-0">
                <p className="text-sm font-medium truncate">{p.title}</p>
                <p className="text-xs text-muted-foreground">
                  {p.author_name} · {p.comment_count} comments · {timeAgo(p.created_at)}
                </p>
              </div>
              {p.tags[0] && <Badge variant="secondary" className="shrink-0">{p.tags[0].replace(/_/g, " ")}</Badge>}
            </Link>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
