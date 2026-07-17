import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** "2h ago", "3d ago", etc. - used throughout the Reddit/Substack-style feeds. */
export function timeAgo(dateString: string): string {
  const date = new Date(dateString);
  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
  if (seconds < 60) return "just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}d ago`;
  const months = Math.floor(days / 30);
  if (months < 12) return `${months}mo ago`;
  return `${Math.floor(months / 12)}y ago`;
}

export function initials(name: string): string {
  return name
    .replace(/^Dr\.?\s*/i, "")
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");
}

/** Deterministic avatar color from a seed string - keeps each doctor's
 * color stable across reloads without storing it server-side. Used as the
 * fallback background behind their initials if the avatar image fails. */
export function avatarColor(seed: string): string {
  const colors = [
    "bg-rose-500", "bg-orange-500", "bg-amber-500", "bg-emerald-500",
    "bg-teal-500", "bg-sky-500", "bg-indigo-500", "bg-violet-500", "bg-fuchsia-500",
  ];
  let hash = 0;
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0;
  return colors[hash % colors.length];
}

function hashSeed(seed: string): number {
  let hash = 0;
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0;
  return hash;
}

/** Real deterministic avatar image from a URL (DiceBear), seeded per doctor
 * so it's stable across reloads. Falls back to initials on load failure. */
export function avatarUrl(seed: string): string {
  const s = encodeURIComponent(seed || "doctor");
  return `https://api.dicebear.com/7.x/avataaars/svg?seed=${s}&backgroundType=gradientLinear`;
}

/** Deterministic cover image for a piece of content (article/case/post),
 * seeded so the same item always shows the same image. */
export function coverImageUrl(seed: string, w = 600, h = 300): string {
  const id = hashSeed(seed) % 1000;
  return `https://picsum.photos/seed/${id}/${w}/${h}`;
}
