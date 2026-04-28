"""
Scraper for prompts.chat
API: /api/prompts?page=N
Returns: {prompts: [{id, title, slug, description, content, ...}]}
"""

import asyncio
from playwright.async_api import async_playwright
from utils import make_prompt, dedup, save_json

SOURCE = "promptschat"
BASE_URL = "https://prompts.chat/prompts"
API_PATH = "/api/prompts"
OUTPUT = "../data/prompts_promptschat.json"

MAX_PAGES = 50


async def scrape() -> list[dict]:
    all_items: list[dict] = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(1500)

        for page_num in range(1, MAX_PAGES + 1):
            result = await page.evaluate(
                """async (path) => {
                    const r = await fetch(path, {credentials: 'include'});
                    if (!r.ok) return null;
                    return await r.json();
                }""",
                f"{API_PATH}?page={page_num}",
            )

            if not result:
                break

            items = result.get("prompts") or []
            if not items:
                break

            all_items.extend(items)
            print(f"  [promptschat] page {page_num}: {len(items)} items (total {len(all_items)})")

            if len(items) < 10:
                break

        await browser.close()

    prompts = [_to_prompt(item) for item in all_items]
    prompts = [p for p in prompts if p]
    prompts = dedup(prompts)
    print(f"[promptschat] total {len(prompts)} unique prompts")
    return prompts


def _to_prompt(item: dict):
    content = item.get("content") or item.get("description") or ""
    if not content:
        return None
    title = item.get("title") or content[:60]
    cat = item.get("category") or {}
    cat_name = cat.get("name") if isinstance(cat, dict) else str(cat or "")

    return make_prompt(
        title=str(title),
        content=str(content),
        source=SOURCE,
        source_url=f"https://prompts.chat/prompts/{item.get('slug', '')}",
        category=cat_name,
        tags=item.get("tags") or [],
        likes=int(item.get("voteCount") or item.get("upvotes") or item.get("likes") or 0),
    )


if __name__ == "__main__":
    results = asyncio.run(scrape())
    save_json(results, OUTPUT)
