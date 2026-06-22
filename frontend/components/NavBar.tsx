"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/", label: "Özet" },
  { href: "/matches", label: "Maçlar" },
  { href: "/predictions", label: "Tahminler" },
];

export default function NavBar() {
  const pathname = usePathname();

  return (
    <header className="border-b border-[var(--turf-line)] bg-[var(--turf-panel)]">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3 sm:px-6">
        <Link
          href="/"
          className="font-display text-2xl font-semibold uppercase tracking-wide text-[var(--chalk)]"
        >
          Futbol<span className="text-[var(--score-amber)]">AI</span>
        </Link>
        <nav className="flex gap-1 font-mono text-xs uppercase tracking-widest">
          {NAV_ITEMS.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`rounded-sm px-3 py-1.5 transition-colors ${
                  isActive
                    ? "bg-[var(--score-amber)] text-[var(--pitch-black)]"
                    : "text-[var(--grass-muted)] hover:text-[var(--chalk)]"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
