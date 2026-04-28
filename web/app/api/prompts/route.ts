import { NextRequest, NextResponse } from "next/server";
import { queryPrompts } from "@/lib/prompts.server";

export async function GET(req: NextRequest) {
  const { searchParams } = req.nextUrl;
  const q = searchParams.get("q") ?? "";
  const category = searchParams.get("category") ?? "all";
  const page = parseInt(searchParams.get("page") ?? "1", 10);
  const limit = parseInt(searchParams.get("limit") ?? "24", 10);

  const result = queryPrompts({ q, category, page, limit });
  return NextResponse.json(result);
}
