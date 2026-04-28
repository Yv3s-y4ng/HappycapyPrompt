"""
Scraper for opennana.com/awesome-prompt-gallery
Step 1: GET https://api.opennana.com/api/prompts?page=N  -> slugs
Step 2: GET https://api.opennana.com/api/prompts/{slug}  -> full prompt
"""

import asyncio
from playwright.async_api import async_playwright
from utils import make_prompt, dedup, save_json

SOURCE = "opennana"
BASE_URL = "https://opennana.com/awesome-prompt-gallery"
LIST_API = "https://api.opennana.com/api/prompts"
DETAIL_API = "https://api.opennana.com/api/prompts/{slug}"
OUTPUT = "../data/prompts_opennana.json"

MAX_PAGES = 30         # 6248 total, ~10/page = ~625 pages; limit to 300 for top prompts
DETAIL_CONCURRENCY = 5


async def scrape() -> list[dict]:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(1500)

        # Step 1: collect slugs
        slugs: list[dict] = []
        for page_num in range(1, MAX_PAGES + 1):
            result = await page.evaluate(
                """async (url) => {
                    const r = await fetch(url, {credentials: 'include'});
                    if (!r.ok) return null;
                    try { return await r.json(); } catch { return null; }
                }""",
                f"{LIST_API}?page={page_num}",
            )

            if not result:
                break

            data = result.get("data") or {}
            items = data.get("items") or []
            if not items:
                break

            slugs.extend(items)
            print(f"  [opennana] list page {page_num}: {len(items)} items (total {len(slugs)})")

            if len(items) < 8:
                break

        print(f"[opennana] collected {len(slugs)} slugs, fetching details...")

        # Step 2: fetch details in batches
        prompts: list[dict] = []
        for i in range(0, len(slugs), DETAIL_CONCURRENCY):
            batch = slugs[i: i + DETAIL_CONCURRENCY]
            tasks = [
                _fetch_detail(page, item["slug"], item.get("title", ""))
                for item in batch
                if item.get("slug")
            ]
            results = await asyncio.gather(*tasks)
            for r in results:
                if r:
                    prompts.append(r)
            if i % 50 == 0:
                print(f"  [opennana] details: {len(prompts)}/{len(slugs)}")

        await browser.close()

    prompts = dedup(prompts)
    prompts.sort(key=lambda x: x.get("likes", 0), reverse=True)
    print(f"[opennana] total {len(prompts)} unique prompts")
    return prompts


async def _fetch_detail(page, slug: str, fallback_title: str) -> dict | None:
    result = await page.evaluate(
        """async (url) => {
            const r = await fetch(url, {credentials: 'include'});
            if (!r.ok) return null;
            try { return await r.json(); } catch { return null; }
        }""",
        DETAIL_API.format(slug=slug),
    )
    if not result:
        return None

    data = result.get("data") or {}
    prompts_list = data.get("prompts") or []
    content_parts = [p.get("text", "") for p in prompts_list if p.get("text")]
    content = "\n\n".join(content_parts).strip()

    if not content:
        return None

    images = [_fix_url(u) for u in (data.get("images") or []) if u]
    thumbnail = _fix_url(data.get("thumbnail") or "")
    if thumbnail and thumbnail not in images:
        images = [thumbnail] + images

    return make_prompt(
        title=str(data.get("title") or fallback_title or slug),
        content=content,
        source=SOURCE,
        source_url=str(data.get("source_url") or f"{BASE_URL}?prompt={slug}"),
        category=str(data.get("media_type") or ""),
        tags=[t.get("name", t) if isinstance(t, dict) else str(t) for t in (data.get("tags") or [])],
        likes=int(data.get("like_count") or data.get("view_count") or 0),
        images=images,
        videos=data.get("video_urls") or [],
        model=str(data.get("model") or ""),
    )


def _fix_url(url: str) -> str:
    if url.startswith("pthumbs/"):
        return "https://img.opennana.com/" + url
    return url


if __name__ == "__main__":
    results = asyncio.run(scrape())
    save_json(results, OUTPUT)
