"""
Scraper for youmind.com/zh-CN/nano-banana-pro-prompts
Strategy: DOM extraction from [data-id] elements.
Text format: ...{title}查看其它模型的结果{desc}提示词{content}立刻尝试
"""

import asyncio
import re
from playwright.async_api import async_playwright
from utils import make_prompt, dedup, save_json

SOURCE = "youmind"
BASE_URL = "https://youmind.com/zh-CN/nano-banana-pro-prompts"
OUTPUT = "../data/prompts_youmind.json"

# Scroll rounds to trigger infinite scroll loading
SCROLL_ROUNDS = 10


async def scrape() -> list[dict]:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
        except Exception as e:
            print(f"[youmind] goto warning: {e}")

        # Wait for first card to appear
        try:
            await page.wait_for_selector("[data-id]", timeout=15000)
        except Exception:
            print("[youmind] no [data-id] found, page may not have loaded")

        # Scroll to trigger lazy loading
        prev_count = 0
        for _ in range(SCROLL_ROUNDS):
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(1200)
            count = await page.evaluate("document.querySelectorAll('[data-id]').length")
            if count == prev_count:
                break
            prev_count = count

        # Extract all [data-id] elements
        raw_items = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('[data-id]')).map(el => ({
                id: el.getAttribute('data-id'),
                text: el.innerText,
                sourceLinks: Array.from(el.querySelectorAll('a[href*="x.com"], a[href*="twitter.com"]'))
                                  .map(a => a.href),
                images: Array.from(el.querySelectorAll('img[src]'))
                              .map(img => img.src)
                              .filter(src => !src.includes('avatar') && !src.includes('icon'))
            }));
        }""")

        await browser.close()

    prompts = [_parse_card(item) for item in raw_items]
    prompts = [p for p in prompts if p]
    prompts = dedup(prompts)
    print(f"[youmind] total {len(prompts)} unique prompts from {len(raw_items)} cards")
    return prompts


def _parse_card(item: dict):
    text: str = item.get("text", "").strip()
    source_links: list = item.get("sourceLinks", [])
    source_url = source_links[0] if source_links else BASE_URL

    # Extract title: between date pattern and "查看其它模型的结果"
    title = ""
    content = ""

    # Try to find prompt content: text after "提示词" (and optional "翻译前")
    content_match = re.search(r"提示词\s*(.*?)(?:立刻尝试|$)", text, re.DOTALL)
    if content_match:
        content = content_match.group(1).strip()

    # Try to find title: between date (e.g. "Nov 21, 2025") and "查看其它"
    title_match = re.search(
        r"(?:\d{4}|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d+,?\s*\d*\s*(.*?)(?:查看其它|$)",
        text,
        re.DOTALL,
    )
    if title_match:
        title = title_match.group(1).strip().split("\n")[0].strip()

    # Also try Chinese date format
    if not title:
        title_match2 = re.search(r"\d{4}年\d+月\d+日\s*(.*?)(?:查看其它|$)", text, re.DOTALL)
        if title_match2:
            title = title_match2.group(1).strip().split("\n")[0].strip()

    if not content:
        return None

    if not title:
        title = content[:60] + ("..." if len(content) > 60 else "")

    return make_prompt(
        title=title,
        content=content,
        source=SOURCE,
        source_url=source_url,
        category="image",
        images=item.get("images") or [],
    )


if __name__ == "__main__":
    results = asyncio.run(scrape())
    save_json(results, OUTPUT)
