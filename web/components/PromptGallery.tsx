"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import { Prompt } from "@/lib/prompts";
import PromptCard from "./PromptCard";
import PromptModal from "./PromptModal";
import SearchBar from "./SearchBar";
import CategoryTabs from "./CategoryTabs";

type PageResult = {
  items: Prompt[];
  total: number;
  page: number;
  limit: number;
  hasMore: boolean;
};

type Props = {
  initialData: PageResult;
  categoryCounts: Record<string, number>;
};

export default function PromptGallery({ initialData, categoryCounts }: Props) {
  const [category, setCategory] = useState("all");
  const [query, setQuery] = useState("");
  const [prompts, setPrompts] = useState<Prompt[]>(initialData.items);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(initialData.hasMore);
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState<Prompt | null>(null);

  const debouncedQuery = useDebounce(query, 300);

  // Fetch when category or search changes
  useEffect(() => {
    (async () => {
      setLoading(true);
      const res = await fetch(
        `/api/prompts?category=${category}&q=${encodeURIComponent(debouncedQuery)}&page=1&limit=24`
      );
      const data: PageResult = await res.json();
      setPrompts(data.items);
      setPage(1);
      setHasMore(data.hasMore);
      setLoading(false);
    })();
  }, [category, debouncedQuery]);

  // Load more
  const loadMore = useCallback(async () => {
    if (loading || !hasMore) return;
    setLoading(true);
    const nextPage = page + 1;
    const res = await fetch(
      `/api/prompts?category=${category}&q=${encodeURIComponent(debouncedQuery)}&page=${nextPage}&limit=24`
    );
    const data: PageResult = await res.json();
    setPrompts((prev) => [...prev, ...data.items]);
    setPage(nextPage);
    setHasMore(data.hasMore);
    setLoading(false);
  }, [loading, hasMore, page, category, debouncedQuery]);

  // Infinite scroll sentinel
  const sentinelRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = sentinelRef.current;
    if (!el) return;
    const obs = new IntersectionObserver(
      (entries) => { if (entries[0].isIntersecting) loadMore(); },
      { rootMargin: "200px" }
    );
    obs.observe(el);
    return () => obs.disconnect();
  }, [loadMore]);

  return (
    <>
      {/* Search + Filters bar */}
      <div className="sticky top-14 z-30 bg-[rgba(252,251,248,0.9)] backdrop-blur-sm border-b border-[#e8e2d9]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-col gap-3">
          <SearchBar value={query} onChange={setQuery} />
          <CategoryTabs active={category} onChange={setCategory} counts={categoryCounts} />
        </div>
      </div>

      {/* Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6">
        {prompts.length === 0 && !loading ? (
          <div className="text-center py-24 text-[#9ca3af]">
            <p className="font-serif text-2xl italic mb-2">没有找到相关 Prompt</p>
            <p className="text-sm">试试其他关键词或分类</p>
          </div>
        ) : (
          <div className="columns-1 sm:columns-2 lg:columns-3 xl:columns-4 gap-4 space-y-4">
            {prompts.map((p) => (
              <div key={p.id} className="break-inside-avoid">
                <PromptCard prompt={p} onClick={setSelected} />
              </div>
            ))}
          </div>
        )}

        {/* Loading skeleton */}
        {loading && (
          <div className="columns-1 sm:columns-2 lg:columns-3 xl:columns-4 gap-4 mt-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="break-inside-avoid mb-4 rounded-xl border border-[#e8e2d9] bg-[#f9f6f1] animate-pulse"
                style={{ height: `${180 + (i % 3) * 60}px` }} />
            ))}
          </div>
        )}

        {/* Sentinel */}
        <div ref={sentinelRef} className="h-4" />

        {/* Total count */}
        {!loading && prompts.length > 0 && (
          <p className="text-center text-xs text-[#9ca3af] mt-6">
            已显示 {prompts.length} / {categoryCounts[category] ?? "?"} 个
          </p>
        )}
      </div>

      {/* Modal */}
      <PromptModal prompt={selected} onClose={() => setSelected(null)} />
    </>
  );
}

function useDebounce<T>(value: T, delay: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(t);
  }, [value, delay]);
  return debounced;
}
