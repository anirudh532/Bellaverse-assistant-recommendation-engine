"use client";

import Link from "next/link";
import SeedButton from "@/components/SeedButton";

export default function HomePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">Bellaverse AI-3</h1>
        <p className="text-slate-500 mt-1">
          Forum Assistant summarization + a rules/ML-blended recommendation engine for
          aesthetic-clinic doctors.
        </p>
      </div>

      <SeedButton />

      <div className="grid sm:grid-cols-3 gap-4">
        <Link href="/forum" className="card hover:border-brand-300 transition">
          <h3 className="font-semibold mb-1">Forum</h3>
          <p className="text-sm text-slate-500">
            Browse discussions and read AI-generated summaries, consensus, and differing viewpoints.
          </p>
        </Link>
        <Link href="/recommendations" className="card hover:border-brand-300 transition">
          <h3 className="font-semibold mb-1">For You</h3>
          <p className="text-sm text-slate-500">
            Personalized feed with explainability and a feedback loop.
          </p>
        </Link>
        <Link href="/admin" className="card hover:border-brand-300 transition">
          <h3 className="font-semibold mb-1">Admin</h3>
          <p className="text-sm text-slate-500">
            Per-post analytics and the moderation review queue.
          </p>
        </Link>
      </div>
    </div>
  );
}
