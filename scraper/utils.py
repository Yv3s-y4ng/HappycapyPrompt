import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


def content_hash(text: str) -> str:
    return hashlib.sha256(text.strip().encode()).hexdigest()


def make_prompt(
    title: str,
    content: str,
    source: str,
    source_url: str = "",
    category: str = "",
    tags: list[str] | None = None,
    likes: int = 0,
    images: list[str] | None = None,
    videos: list[str] | None = None,
    model: str = "",
) -> dict:
    return {
        "id": str(uuid.uuid4()),
        "title": title.strip(),
        "content": content.strip(),
        "category": (category or "").strip(),
        "tags": tags or [],
        "source": source,
        "source_url": source_url,
        "likes": likes,
        "images": images or [],
        "videos": videos or [],
        "model": model,
        "content_hash": content_hash(content),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def dedup(prompts: list[dict]) -> list[dict]:
    seen = set()
    result = []
    for p in prompts:
        h = p.get("content_hash") or content_hash(p["content"])
        if h not in seen:
            seen.add(h)
            result.append(p)
    return result


def save_json(prompts: list[dict], path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(prompts, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(prompts)} prompts to {path}")


def load_json(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
