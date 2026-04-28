"""
Import prompts.json into Supabase.
Usage: python import_to_supabase.py [--path ../data/prompts.json]
Requires .env with SUPABASE_URL and SUPABASE_SERVICE_KEY.
"""

import argparse
import os
from dotenv import load_dotenv
from supabase import create_client
from utils import load_json

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SERVICE_KEY = os.environ["SUPABASE_SERVICE_KEY"]

BATCH_SIZE = 100


def main(path: str):
    prompts = load_json(path)
    print(f"Loaded {len(prompts)} prompts from {path}")

    client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

    inserted = 0
    skipped = 0

    for i in range(0, len(prompts), BATCH_SIZE):
        batch = prompts[i : i + BATCH_SIZE]
        # Remove auto-generated id so Supabase generates its own
        rows = [{k: v for k, v in p.items() if k != "id"} for p in batch]

        resp = (
            client.table("prompts")
            .upsert(rows, on_conflict="content_hash")
            .execute()
        )

        count = len(resp.data) if resp.data else 0
        inserted += count
        skipped += len(batch) - count
        print(f"  Batch {i // BATCH_SIZE + 1}: {count} upserted")

    print(f"\nDone — inserted/updated: {inserted}, skipped: {skipped}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default="../data/prompts.json")
    args = parser.parse_args()
    main(args.path)
