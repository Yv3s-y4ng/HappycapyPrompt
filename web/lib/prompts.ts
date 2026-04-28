// Client-safe types and constants only — no fs/path imports

export type Prompt = {
  id: string;
  title: string;
  content: string;
  category: string;
  tags: string[];
  source: string;
  source_url: string;
  likes: number;
  images: string[];
  videos: string[];
  model: string;
  content_hash: string;
  created_at: string;
};

export const CATEGORIES: { id: string; label: string; emoji: string; raw: string[] }[] = [
  { id: "all",      label: "全部",     emoji: "",   raw: [] },
  { id: "image",    label: "AI 生图",  emoji: "🎨", raw: ["image", "Image Generation", "Video Generation"] },
  { id: "coding",   label: "编程",     emoji: "💻", raw: ["Coding", "Web Development", "Mobile Development", "Vibe Coding", "DevOps"] },
  { id: "writing",  label: "写作",     emoji: "✍️", raw: ["Writing", "Creative", "Academic Writing", "Blog Writing", "Copywriting", "Technical Writing"] },
  { id: "agent",    label: "AI Agent", emoji: "🤖", raw: ["Agent Skill", "Agent Workflows", "Automations", "Automation & Workflows", "Workflows"] },
  { id: "business", label: "商业",     emoji: "📊", raw: ["Business", "Business Strategy", "Business Planning", "Marketing", "Marketing & Sales", "Market Analysis", "Research & Analysis", "HR & Recruiting", "Finance & Budgeting", "Startup & Entrepreneurship", "Sales"] },
  { id: "education",label: "教育",     emoji: "🎓", raw: ["Education", "Teaching & Instruction", "Learning & Skills", "Academic Writing", "Exam Preparation", "Tutoring & Homework Help", "Language Learning", "STEM & Science", "Course Creation", "Kids & Early Learning"] },
];

export function getCategoryId(raw: string): string {
  for (const cat of CATEGORIES) {
    if (cat.raw.includes(raw)) return cat.id;
  }
  return "other";
}
