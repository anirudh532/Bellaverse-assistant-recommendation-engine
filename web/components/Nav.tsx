"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import DoctorSelector from "./DoctorSelector";

const LINKS = [
  { href: "/", label: "Home" },
  { href: "/forum", label: "Forum" },
  { href: "/recommendations", label: "For You" },
  { href: "/profile", label: "Profile" },
  { href: "/admin", label: "Admin" },
];

export default function Nav() {
  const pathname = usePathname();

  return (
    <header className="border-b border-slate-200 bg-white sticky top-0 z-10">
      <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between gap-4">
        <div className="flex items-center gap-6">
          <Link href="/" className="font-semibold text-brand-700">
            Bellaverse <span className="text-slate-400 font-normal">AI-3</span>
          </Link>
          <nav className="flex gap-4 text-sm">
            {LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={
                  pathname === link.href
                    ? "text-brand-600 font-medium"
                    : "text-slate-500 hover:text-slate-800"
                }
              >
                {link.label}
              </Link>
            ))}
          </nav>
        </div>
        <DoctorSelector />
      </div>
    </header>
  );
}
