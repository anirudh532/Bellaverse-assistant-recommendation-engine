"use client";

import { useRouter } from "next/navigation";
import { LogOut, Settings, ChevronsUpDown } from "lucide-react";
import { useDoctor } from "@/lib/doctor-context";
import { useDoctor as useDoctorQuery } from "@/lib/queries";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import {
  DropdownMenu, DropdownMenuContent, DropdownMenuItem,
  DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { cn, initials, avatarColor, avatarUrl } from "@/lib/utils";

export default function AccountMenu() {
  const router = useRouter();
  const { doctorId, logout } = useDoctor();
  const { data: doctor, isLoading } = useDoctorQuery(doctorId);

  if (!doctorId) {
    return (
      <button
        onClick={() => router.push("/login")}
        className="text-sm font-medium text-primary hover:underline"
      >
        Sign in
      </button>
    );
  }

  // A doctor IS selected but their profile hasn't loaded yet - show a
  // placeholder instead of briefly flashing "Sign in", which would be
  // misleading (and previously caused a jarring flicker on every page load).
  if (isLoading || !doctor) {
    return (
      <div className="flex items-center gap-2 px-2 py-1.5">
        <Skeleton className="h-7 w-7 rounded-full" />
        <Skeleton className="h-4 w-20 hidden sm:block" />
      </div>
    );
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <button className="flex items-center gap-2 rounded-lg px-2 py-1.5 hover:bg-accent transition-colors">
          <Avatar className="h-7 w-7">
            <AvatarImage src={avatarUrl(doctor.avatar_seed || doctor.id)} alt={doctor.name} />
            <AvatarFallback className={cn("text-white text-xs", avatarColor(doctor.avatar_seed || doctor.id))}>
              {initials(doctor.name)}
            </AvatarFallback>
          </Avatar>
          <span className="text-sm font-medium hidden sm:inline">{doctor.name}</span>
          <ChevronsUpDown className="h-3.5 w-3.5 text-muted-foreground" />
        </button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DropdownMenuLabel>{doctor.name}</DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuItem onClick={() => router.push("/profile")}>
          <Settings />
          Edit profile
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => router.push("/login")}>
          <ChevronsUpDown />
          Switch doctor
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem
          onClick={() => {
            logout();
            router.push("/login");
          }}
          className="text-destructive focus:text-destructive"
        >
          <LogOut />
          Log out
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
