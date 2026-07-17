"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles, Search, Stethoscope } from "lucide-react";
import { useDoctors, useSpecialties } from "@/lib/queries";
import { useDoctor } from "@/lib/doctor-context";
import { Input } from "@/components/ui/input";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { cn, initials, avatarColor, avatarUrl } from "@/lib/utils";

export default function LoginPage() {
  const router = useRouter();
  const { setDoctorId } = useDoctor();
  const { data: doctors, isLoading, isError } = useDoctors();
  const { data: specialties } = useSpecialties();
  const [query, setQuery] = useState("");

  const specialtyById = useMemo(() => {
    const map = new Map<string, string>();
    specialties?.forEach((s) => map.set(s.id, s.name));
    return map;
  }, [specialties]);

  const filtered = useMemo(() => {
    if (!doctors) return [];
    const q = query.trim().toLowerCase();
    if (!q) return doctors;
    return doctors.filter(
      (d) =>
        d.name.toLowerCase().includes(q) ||
        (d.specialty_id && specialtyById.get(d.specialty_id)?.toLowerCase().includes(q))
    );
  }, [doctors, query, specialtyById]);

  const handleSelect = (id: string) => {
    setDoctorId(id);
    router.push("/");
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-accent/40 via-background to-background flex flex-col items-center px-4 py-16">
      <div className="flex items-center gap-2 mb-2">
        <div className="h-9 w-9 rounded-xl bg-primary text-primary-foreground flex items-center justify-center">
          <Sparkles className="h-5 w-5" />
        </div>
        <span className="text-lg font-semibold tracking-tight">Bellaverse AI-3</span>
      </div>
      <h1 className="text-2xl font-semibold text-foreground mt-4">Sign in as a doctor</h1>
      <p className="text-sm text-muted-foreground mt-1 text-center max-w-md">
        Demo environment - no password needed. Pick any seeded doctor profile to explore the
        Forum Assistant and your personalized recommendation feed as them.
      </p>

      <div className="relative w-full max-w-md mt-6">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input
          placeholder="Search by name or specialty..."
          className="pl-9"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </div>

      <div className="w-full max-w-2xl mt-6">
        {isError && (
          <Card className="p-6 text-center text-sm text-muted-foreground">
            Couldn't reach the backend. Make sure the API is running, then seed the database from
            the dashboard.
          </Card>
        )}

        {isLoading && (
          <div className="grid sm:grid-cols-2 gap-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-20 w-full" />
            ))}
          </div>
        )}

        {!isLoading && doctors && doctors.length === 0 && (
          <Card className="p-8 text-center">
            <Stethoscope className="h-8 w-8 mx-auto text-muted-foreground mb-2" />
            <p className="text-sm font-medium">No doctors yet</p>
            <p className="text-sm text-muted-foreground mt-1">
              Seed the database first, then come back here to sign in.
            </p>
          </Card>
        )}

        <div className="grid sm:grid-cols-2 gap-3">
          {filtered.map((d) => (
            <button
              key={d.id}
              onClick={() => handleSelect(d.id)}
              className="text-left"
            >
              <Card className="p-4 flex items-center gap-3 hover:border-primary/50 hover:shadow-md transition-all cursor-pointer">
                <Avatar className="h-11 w-11">
                  <AvatarImage src={avatarUrl(d.avatar_seed || d.id)} alt={d.name} />
                  <AvatarFallback className={cn("text-white", avatarColor(d.avatar_seed || d.id))}>
                    {initials(d.name)}
                  </AvatarFallback>
                </Avatar>
                <div className="min-w-0">
                  <p className="font-medium text-sm truncate">{d.name}</p>
                  <div className="flex items-center gap-1.5 mt-0.5 flex-wrap">
                    {d.specialty_id && (
                      <Badge variant="secondary" className="text-[10px] px-1.5 py-0">
                        {specialtyById.get(d.specialty_id) || "Specialty"}
                      </Badge>
                    )}
                    <span className="text-xs text-muted-foreground">{d.years_experience} yrs</span>
                  </div>
                </div>
              </Card>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
