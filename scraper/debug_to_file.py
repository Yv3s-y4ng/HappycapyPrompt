"""
Debug: write DOM structure to file (avoids Windows GBK terminal encoding issues).
Usage: python debug_to_file.py <url> <output_file>
"""

import asyncio
import json
import sys
from playwright.async_api import async_playwright


async def inspect(url: str, out_path: str):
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

        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        except Exception as e:
            pass

        await page.wait_for_timeout(3000)
        for _ in range(8):
            await page.evaluate("window.scrollBy(0, window.innerHeight)")
            await page.wait_for_timeout(600)
        await page.wait_for_timeout(2000)

        selectors = [
            "article", "section", ".card", "[class*='card']",
            "[class*='prompt']", "[class*='item']", "[class*='grid'] > div",
            "li", "main > div > div", "[data-id]", "[class*='row']",
        ]

        result = {"url": url, "selectors": {}, "api": [], "body_html": ""}

        for sel in selectors:
            try:
                els = await page.query_selector_all(sel)
                if els:
                    samples = []
                    for el in els[:5]:
                        txt = (await el.inner_text())[:200].strip()
                        html = (await el.inner_html())[:500].strip()
                        samples.append({"text": txt, "html": html})
                    result["selectors"][sel] = {"count": len(els), "samples": samples}
            except Exception:
                pass

        result["api"] = [{"url": h["url"], "status": h["status"],
                          "preview": str(h["data"])[:1000]} for h in api_hits]
        result["body_html"] = await page.inner_html("body")

        await browser.close()

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"Written to {out_path}")


if __name__ == "__main__":
    url = sys.argv[1]
    out = sys.argv[2]
    asyncio.run(inspect(url, out))
