"use client";

import { useState } from "react";
import { Prompt, CATEGORIES, getCategoryId } from "@/lib/prompts";
import { fixImageUrl } from "@/lib/imageUrl";

function ImageWithFallback({ urls, alt }: { urls: string[]; alt: string }) {
  const [idx, setIdx] = useState(0);
  const [hide, setHide] = useState(false);

  if (hide || urls.length === 0) return null;

  return (
    <div className="overflow-hidden bg-[#ede8e0]">
      <img
        key={urls[idx]}
        src={urls[idx]}
        alt={alt}
        className="w-full h-auto block group-hover:scale-[1.02] transition-transform duration-300"
        loading="lazy"
        onError={() => {
          if (idx + 1 < urls.length) {
            setIdx(i => i + 1);
          } else {
            setHide(true);
          }
        }}
      />
    </div>
  );
}

type Props = {
  prompt: Prompt;
  onClick: (prompt: Prompt) => void;
};

export default function PromptCard({ prompt, onClick }: Props) {
  const catId = getCategoryId(prompt.category);
  const cat = CATEGORIES.find((c) => c.id === catId);
  const hasImage = prompt.images && prompt.images.length > 0;
  const imageUrl = hasImage ? fixImageUrl(prompt.images[0]) : "";
  // Try fallback images if first fails — pick the one most likely to work (202604+)
  const allImageUrls = (prompt.images || []).map(fixImageUrl);

  return (
    <div
      onClick={() => onClick(prompt)}
      className="cursor-pointer rounded-xl border border-[#e8e2d9] bg-[#f9f6f1] hover:border-[#c8b8a8] hover:shadow-sm transition-all duration-200 overflow-hidden group"
    >
      {hasImage && (
        <ImageWithFallback
          urls={allImageUrls}
          alt={prompt.title}
        />
      )}
      <div className="p-4">
        <h3 className="font-serif text-base leading-snug text-[#2e2929] mb-2 line-clamp-2">
          {prompt.title}
        </h3>
        <p className="text-sm text-[#6b7280] line-clamp-3 leading-relaxed mb-3">
          {prompt.content}
        </p>
        <div className="flex items-center justify-between">
          <span className="text-xs text-[#6b7280] bg-[#ede8e0] px-2 py-0.5 rounded-full">
            {cat?.emoji} {cat?.id !== "all" ? cat?.label : prompt.category || "其他"}
          </span>
          {prompt.model && (
            <span className="text-xs text-[#9ca3af]">{prompt.model}</span>
          )}
        </div>
      </div>
    </div>
  );
}
