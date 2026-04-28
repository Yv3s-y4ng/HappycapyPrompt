"""
Run all scrapers and merge results into data/prompts.json
Usage: python merge_all.py
"""

import asyncio
from scrape_youmind import scrape as scrape_youmind
from scrape_promptschat import scrape as scrape_promptschat
from scrape_opennana import scrape as scrape_opennana
from utils import dedup, save_json

OUTPUT = "../data/prompts.json"


async def main():
    print("=== Scraping youmind.com ===")
    youmind = await scrape_youmind()

    print("\n=== Scraping prompts.chat ===")
    promptschat = await scrape_promptschat()

    print("\n=== Scraping opennana.com ===")
    opennana = await scrape_opennana()

    all_prompts = youmind + promptschat + opennana
    all_prompts = dedup(all_prompts)

    # Sort: has image first, then by likes desc
    all_prompts.sort(
        key=lambda x: (1 if x.get("images") else 0, x.get("likes", 0)),
        reverse=True,
    )

    save_json(all_prompts, OUTPUT)
    print(f"\n=== Done: {len(all_prompts)} total unique prompts ===")


if __name__ == "__main__":
    asyncio.run(main())
