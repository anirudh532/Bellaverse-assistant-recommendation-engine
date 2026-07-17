import type { Metadata } from "next";
import "./globals.css";
import { DoctorProvider } from "@/lib/doctor-context";
import { QueryProvider } from "@/lib/query-provider";
import { TooltipProvider } from "@/components/ui/tooltip";
import { Toaster } from "@/components/ui/sonner";
import Nav from "@/components/Nav";
import AuthGate from "@/components/AuthGate";

export const metadata: Metadata = {
  title: "Bellaverse AI-3 - Forum Assistant & Recommendations",
  description: "Forum summarization and personalized recommendations for aesthetic-clinic doctors.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <QueryProvider>
          <DoctorProvider>
            <TooltipProvider delayDuration={200}>
              <AuthGate>
                <Nav />
                <main className="max-w-5xl mx-auto px-4 py-6">{children}</main>
              </AuthGate>
              <Toaster />
            </TooltipProvider>
          </DoctorProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
