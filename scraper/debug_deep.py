"""
Deep DOM inspection: find prompt card selectors on a page.
Usage: python debug_deep.py <url> [html_chars]
"""

import asyncio
import sys
from playwright.async_api import async_playwright


async def deep_inspect(url: str, html_chars: int = 8000):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        # Capture all JSON responses regardless of URL
        api_hits = []
        async def on_response(resp):
            ct = resp.headers.get("content-type", "")
            if "json" in ct:
                try:
                    data = await resp.json()
                    api_hits.append({"url": resp.url, "status": resp.status, "snippet": str(data)[:400]})
                except Exception:
                    pass
        page.on("response", on_response)

        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        except Exception as e:
            print(f"goto error: {e}")

        await page.wait_for_timeout(3000)

        for _ in range(8):
            await page.evaluate("window.scrollBy(0, window.innerHeight)")
            await page.wait_for_timeout(600)

        await page.wait_for_timeout(2000)

        # Try common card selectors and report counts
        selectors = [
            "article", "section", ".card", "[class*='card']",
            "[class*='prompt']", "[class*='item']", "[class*='grid'] > div",
            "li", "[class*='list'] > div", "[data-id]", "[class*='row']",
            "main > div > div", "main article", ".prose",
        ]
        print("\n=== Selector hit counts ===")
        for sel in selectors:
            try:
                els = await page.query_selector_all(sel)
                if els:
                    print(f"  {sel!r:40s} => {len(els)} elements")
                    if len(els) <= 5:
                        for el in els[:3]:
                            txt = (await el.inner_text())[:80].replace("\n", " ")
                            print(f"      text: {txt}")
            except Exception:
                pass

        # Dump full page HTML
        body = await page.inner_html("body")
        print(f"\n=== Body HTML (first {html_chars} chars) ===\n{body[:html_chars]}")

        print(f"\n=== All JSON API responses ({len(api_hits)}) ===")
        for h in api_hits:
            print(f"  [{h['status']}] {h['url']}\n       {h['snippet']}\n")

        await browser.close()


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://prompts.chat"
    chars = int(sys.argv[2]) if len(sys.argv) > 2 else 8000
    asyncio.run(deep_inspect(url, chars))
