"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { UserRound, Sparkles, ArrowRight } from "lucide-react";
import { useDoctor as useDoctorQuery, useSpecialties, useUpdateProfile } from "@/lib/queries";
import { useDoctor } from "@/lib/doctor-context";
import type { Doctor } from "@/lib/types";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Label } from "@/components/ui/label";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import PipelineInfoButton from "@/components/PipelineInfoButton";
import { cn, initials, avatarColor, avatarUrl } from "@/lib/utils";

const INTEREST_OPTIONS = [
  "botulinum_toxin", "dermal_fillers", "laser_treatments", "thread_lifts",
  "skincare", "body_contouring", "patient_safety", "practice_management",
  "regenerative_medicine", "hair_restoration",
];
const CONTENT_PREF_OPTIONS = ["forum_post", "article", "clinical_case"];

export default function ProfilePage() {
  const { doctorId } = useDoctor();
  const { data: doctorData, isLoading } = useDoctorQuery(doctorId);
  const { data: specialties } = useSpecialties();
  const updateProfile = useUpdateProfile();

  const [draft, setDraft] = useState<Doctor | null>(null);

  useEffect(() => {
    if (doctorData) setDraft(doctorData);
  }, [doctorData]);

  const toggle = (list: string[], value: string) =>
    list.includes(value) ? list.filter((v) => v !== value) : [...list, value];

  const handleSave = () => {
    if (!draft) return;
    updateProfile.mutate({
      id: draft.id,
      body: {
        interests: draft.interests,
        content_preferences: draft.content_preferences,
        practice_type: draft.practice_type,
        specialty_id: draft.specialty_id ?? undefined,
      },
    });
  };

  if (!doctorId) return <p className="text-sm text-muted-foreground">Sign in to view your profile.</p>;
  if (isLoading || !draft) {
    return (
      <div className="space-y-4 max-w-2xl">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  return (
    <div className="space-y-5 max-w-2xl">
      <div className="flex items-center gap-3">
        <Avatar className="h-12 w-12">
          <AvatarImage src={avatarUrl(draft.avatar_seed || draft.id)} alt={draft.name} />
          <AvatarFallback className={cn("text-white", avatarColor(draft.avatar_seed || draft.id))}>
            {initials(draft.name)}
          </AvatarFallback>
        </Avatar>
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight">{draft.name}</h1>
            <PipelineInfoButton pipeline="profile" />
          </div>
          <p className="text-sm text-muted-foreground">
            {draft.email} · {draft.years_experience} yrs experience · Reg #{draft.registration_no}
          </p>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base flex items-center gap-2">
            <UserRound className="h-4 w-4 text-muted-foreground" /> Preferences
          </CardTitle>
          <CardDescription>Drives the recommendation engine's declared-match scoring.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-5">
          <div>
            <Label>Specialty</Label>
            <select
              className="mt-1.5 w-full h-9 rounded-lg border border-input bg-background px-3 text-sm"
              value={draft.specialty_id ?? ""}
              onChange={(e) => setDraft({ ...draft, specialty_id: e.target.value })}
            >
              {specialties?.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>

          <div>
            <Label>Practice Type</Label>
            <select
              className="mt-1.5 w-full h-9 rounded-lg border border-input bg-background px-3 text-sm"
              value={draft.practice_type}
              onChange={(e) => setDraft({ ...draft, practice_type: e.target.value })}
            >
              <option value="solo_clinic">Solo Clinic</option>
              <option value="group_practice">Group Practice</option>
              <option value="hospital">Hospital</option>
            </select>
          </div>

          <div>
            <Label>Topic Interests</Label>
            <div className="flex flex-wrap gap-2 mt-1.5">
              {INTEREST_OPTIONS.map((opt) => (
                <button key={opt} type="button" onClick={() => setDraft({ ...draft, interests: toggle(draft.interests, opt) })}>
                  <Badge variant={draft.interests.includes(opt) ? "default" : "outline"} className="cursor-pointer">
                    {opt.replace(/_/g, " ")}
                  </Badge>
                </button>
              ))}
            </div>
          </div>

          <div>
            <Label>Content Preferences</Label>
            <div className="flex flex-wrap gap-2 mt-1.5">
              {CONTENT_PREF_OPTIONS.map((opt) => (
                <button key={opt} type="button" onClick={() => setDraft({ ...draft, content_preferences: toggle(draft.content_preferences, opt) })}>
                  <Badge variant={draft.content_preferences.includes(opt) ? "default" : "outline"} className="cursor-pointer">
                    {opt.replace(/_/g, " ")}
                  </Badge>
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Button onClick={handleSave} disabled={updateProfile.isPending}>
              {updateProfile.isPending ? "Saving..." : "Save Preferences"}
            </Button>
            {updateProfile.isSuccess && (
              <Link
                href="/recommendations"
                className="inline-flex items-center gap-1.5 text-sm font-medium text-primary hover:underline animate-in"
              >
                <Sparkles className="h-3.5 w-3.5" />
                View your updated feed
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
