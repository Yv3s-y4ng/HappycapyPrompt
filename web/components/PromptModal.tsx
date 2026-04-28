"use client";

import { useEffect, useState } from "react";
import { Prompt } from "@/lib/prompts";
import { fixImageUrl } from "@/lib/imageUrl";

type Props = {
  prompt: Prompt | null;
  onClose: () => void;
};

export default function PromptModal({ prompt, onClose }: Props) {
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!prompt) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [prompt, onClose]);

  useEffect(() => {
    setCopied(false);
  }, [prompt]);

  if (!prompt) return null;

  const handleCopy = async () => {
    await navigator.clipboard.writeText(prompt.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-0 sm:p-4"
      onClick={onClose}
    >
      <div className="absolute inset-0 bg-black/40 backdrop-blur-sm" />

      <div
        className="relative z-10 w-full sm:max-w-2xl max-h-[90vh] sm:max-h-[80vh] bg-[#fcfbf8] sm:rounded-2xl rounded-t-2xl overflow-hidden flex flex-col shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex-shrink-0 flex items-start justify-between p-5 border-b border-[#e8e2d9]">
          <div className="flex-1 pr-4">
            <h2 className="font-serif text-xl text-[#2e2929] leading-snug">
              {prompt.title}
            </h2>
            <div className="flex items-center gap-2 mt-1.5">
              {prompt.category && (
                <span className="text-xs text-[#6b7280] bg-[#ede8e0] px-2 py-0.5 rounded-full">
                  {prompt.category}
                </span>
              )}
              {prompt.model && (
                <span className="text-xs text-[#9ca3af]">{prompt.model}</span>
              )}
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-[#9ca3af] hover:text-[#2e2929] transition-colors p-1"
          >
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path d="M15 5L5 15M5 5l10 10" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
            </svg>
          </button>
        </div>

        {/* Image */}
        {prompt.images?.[0] && (
          <div className="flex-shrink-0 border-b border-[#e8e2d9] max-h-[45vh] overflow-hidden">
            <img
              src={fixImageUrl(prompt.images[0])}
              alt={prompt.title}
              className="w-full h-auto block"
              onError={(e) => {
                (e.target as HTMLImageElement).parentElement!.style.display = "none";
              }}
            />
          </div>
        )}

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-5">
          <pre className="text-sm text-[#2e2929] whitespace-pre-wrap font-mono leading-relaxed bg-[#f9f6f1] rounded-xl p-4 border border-[#e8e2d9]">
            {prompt.content}
          </pre>
        </div>

        {/* Footer */}
        <div className="flex-shrink-0 p-4 border-t border-[#e8e2d9]">
          <button
            onClick={handleCopy}
            className={`w-full py-2.5 rounded-full text-sm font-medium transition-all duration-200 ${
              copied
                ? "bg-[#ff6b4a] text-white"
                : "bg-[#000] text-white hover:bg-[#1a1a1a]"
            }`}
          >
            {copied ? "已复制 ✓" : "复制 Prompt"}
          </button>
        </div>
      </div>
    </div>
  );
}
