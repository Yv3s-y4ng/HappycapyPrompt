import fs from "fs";
import path from "path";
import type { Prompt } from "./prompts";
import { CATEGORIES } from "./prompts";

export { CATEGORIES } from "./prompts";
export type { Prompt } from "./prompts";

export function getAllPrompts(): Prompt[] {
  const filePath = path.join(process.cwd(), "public", "prompts.json");
  const raw = fs.readFileSync(filePath, "utf-8");
  return JSON.parse(raw) as Prompt[];
}

export type PromptQuery = {
  q?: string;
  category?: string;
  page?: number;
  limit?: number;
};

export function queryPrompts(params: PromptQuery) {
  const { q = "", category = "all", page = 1, limit = 24 } = params;
  let prompts = getAllPrompts();

  if (category !== "all") {
    const cat = CATEGORIES.find((c) => c.id === category);
    if (cat) {
      prompts = prompts.filter((p) => cat.raw.includes(p.category));
    }
  }

  if (q.trim()) {
    const query = q.toLowerCase();
    prompts = prompts.filter(
      (p) =>
        p.title.toLowerCase().includes(query) ||
        p.content.toLowerCase().includes(query) ||
        p.category.toLowerCase().includes(query)
    );
  }

  // Sort: has likely-valid image first (non-202603), then by likes desc
  const hasValidImage = (p: Prompt) => {
    if (!p.images?.length) return false;
    // 202603 images are mostly 404; skip them
    return p.images.some((url) => !url.includes("/202603/"));
  };

  prompts = [...prompts].sort((a, b) => {
    const imgA = hasValidImage(a) ? 1 : 0;
    const imgB = hasValidImage(b) ? 1 : 0;
    if (imgB !== imgA) return imgB - imgA;
    return (b.likes ?? 0) - (a.likes ?? 0);
  });

  const total = prompts.length;
  const start = (page - 1) * limit;
  const items = prompts.slice(start, start + limit);

  return { items, total, page, limit, hasMore: start + limit < total };
}
