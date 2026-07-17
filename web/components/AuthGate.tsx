"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useDoctor } from "@/lib/doctor-context";

/** Redirects to /login when no doctor is "signed in". Renders nothing
 * (avoids a content flash) until localStorage has been checked. */
export default function AuthGate({ children }: { children: React.ReactNode }) {
  const { doctorId, isHydrated } = useDoctor();
  const pathname = usePathname();
  const router = useRouter();

  const isLoginRoute = pathname === "/login";

  useEffect(() => {
    if (isHydrated && !doctorId && !isLoginRoute) {
      router.replace("/login");
    }
  }, [isHydrated, doctorId, isLoginRoute, router]);

  if (!isHydrated) return null;
  if (!doctorId && !isLoginRoute) return null;

  return <>{children}</>;
}
