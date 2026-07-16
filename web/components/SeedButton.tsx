"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import type { SeedStatus } from "@/lib/types";

export default function SeedButton() {
  const [status, setStatus] = useState<SeedStatus | null>(null);
  const [starting, setStarting] = useState(false);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const poll = () => {
    if (pollRef.current) return;
    pollRef.current = setInterval(async () => {
      try {
        const s = await api.getSeedStatus();
        setStatus(s);
        if (!s.running) {
          if (pollRef.current) clearInterval(pollRef.current);
          pollRef.current = null;
        }
      } catch {
        if (pollRef.current) clearInterval(pollRef.current);
        pollRef.current = null;
      }
    }, 900);
  };

  useEffect(() => {
    api.getSeedStatus().then((s) => {
      setStatus(s);
      if (s.running) poll();
    }).catch(() => {});
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSeed = async () => {
    setStarting(true);
    try {
      const s = await api.runSeed();
      setStatus(s);
      poll();
    } catch (e) {
      setStatus({ running: false, step: "error", percent: 0, detail: "", done: false, error: String(e) });
    } finally {
      setStarting(false);
    }
  };

  const running = status?.running ?? false;

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="font-semibold text-slate-800">Demo Data</h3>
          <p className="text-sm text-slate-500">
            Populate doctors, forum threads, articles, clinical cases, and train the recommendation ranker.
          </p>
        </div>
        <button className="btn-primary" onClick={handleSeed} disabled={running || starting}>
          {running ? "Seeding..." : "Seed Database"}
        </button>
      </div>

      {status && (status.running || status.done || status.error) && (
        <div className="mt-2">
          <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
            <div
              className={`h-full transition-all duration-300 ${status.error ? "bg-red-400" : "bg-brand-500"}`}
              style={{ width: `${status.error ? 100 : status.percent}%` }}
            />
          </div>
          <p className="text-xs text-slate-500 mt-1">
            {status.error
              ? `Failed: ${status.error}`
              : `${status.step} (${status.percent}%) ${status.detail || ""}`}
          </p>
        </div>
      )}
    </div>
  );
}
