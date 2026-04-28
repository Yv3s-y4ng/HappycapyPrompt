"""
Debug: dump HTML structure and API calls for a target URL.
Usage: python debug_inspect.py <url>
"""

import asyncio
import sys
from playwright.async_api import async_playwright


async def inspect(url: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        api_hits = []

        async def on_response(resp):
            ct = resp.headers.get("content-type", "")
            if "json" in ct:
                try:
                    data = await resp.json()
                    api_hits.append({"url": resp.url, "status": resp.status, "data": data})
                except Exception:
                    pass

        page.on("response", on_response)

        print(f"Navigating to {url} ...")
        await page.goto(url, wait_until="networkidle", timeout=30000)

        # Scroll a few times
        for _ in range(5):
            await page.evaluate("window.scrollBy(0, window.innerHeight)")
            await page.wait_for_timeout(800)

        # Print JSON API calls
        print(f"\n=== JSON API responses ({len(api_hits)}) ===")
        for hit in api_hits:
            d = hit["data"]
            preview = str(d)[:300]
            print(f"  [{hit['status']}] {hit['url']}")
            print(f"       {preview}\n")

        # Dump first 3000 chars of body HTML
        body = await page.inner_html("body")
        print(f"\n=== Body HTML (first 3000 chars) ===\n{body[:3000]}")

        await browser.close()


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://prompts.chat"
    asyncio.run(inspect(url))
