import type { Metadata } from "next";
import "./globals.css";
import { DoctorProvider } from "@/lib/doctor-context";
import Nav from "@/components/Nav";

export const metadata: Metadata = {
  title: "Bellaverse AI-3 - Forum Assistant & Recommendations",
  description: "Forum summarization and personalized recommendations for aesthetic-clinic doctors.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <DoctorProvider>
          <Nav />
          <main className="max-w-5xl mx-auto px-4 py-6">{children}</main>
        </DoctorProvider>
      </body>
    </html>
  );
}
