"use client";

import { CATEGORIES } from "@/lib/prompts";

type Props = {
  active: string;
  onChange: (id: string) => void;
  counts: Record<string, number>;
};

export default function CategoryTabs({ active, onChange, counts }: Props) {
  return (
    <div className="flex gap-2 overflow-x-auto pb-1 scrollbar-none">
      {CATEGORIES.map((cat) => {
        const isActive = active === cat.id;
        const count = counts[cat.id] ?? 0;
        return (
          <button
            key={cat.id}
            onClick={() => onChange(cat.id)}
            className={`flex-shrink-0 flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-sm font-medium transition-all duration-150 ${
              isActive
                ? "bg-[#2e2929] text-white"
                : "bg-transparent text-[#6b7280] hover:text-[#2e2929] hover:bg-[#f0ebe3]"
            }`}
          >
            {cat.emoji && <span>{cat.emoji}</span>}
            <span>{cat.label}</span>
            {count > 0 && (
              <span className={`text-xs ${isActive ? "text-white/60" : "text-[#9ca3af]"}`}>
                {count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
