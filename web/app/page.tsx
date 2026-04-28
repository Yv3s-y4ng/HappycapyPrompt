import PromptGallery from "@/components/PromptGallery";
import { queryPrompts, CATEGORIES } from "@/lib/prompts.server";

export default function Home() {
  // Server-side: get initial data + counts per category
  const initial = queryPrompts({ category: "all", page: 1, limit: 24 });

  const counts: Record<string, number> = { all: 0 };
  for (const cat of CATEGORIES) {
    if (cat.id === "all") {
      counts.all = queryPrompts({ category: "all", limit: 99999 }).total;
    } else {
      counts[cat.id] = queryPrompts({ category: cat.id, limit: 1 }).total;
    }
  }

  return (
    <main>
      {/* Navbar */}
      <header className="sticky top-0 z-40 backdrop-blur-md bg-[rgba(252,251,248,0.85)] border-b border-[#e8e2d9]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between gap-4">
          <a href="/" className="font-serif text-xl italic text-[#2e2929] shrink-0">
            HappycapyPrompt
          </a>
          <p className="text-sm text-[#9ca3af] hidden sm:block">
            {counts.all.toLocaleString()} 个精选 Prompt
          </p>
        </div>
      </header>

      {/* Gallery */}
      <PromptGallery initialData={initial} categoryCounts={counts} />
    </main>
  );
}
