from typing import Any, Dict


def normalize_article(raw: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "title": raw.get("title") or "No Title",
        "url": raw.get("url"),
        "source": (raw.get("source") or {}).get("name") or "Unknown Source",
        "publishedAt": raw.get("publishedAt") or "Unknown Date",
        "description": raw.get("description") or "",
        "content": raw.get("content") or "",
        "image": raw.get("image"),
    }
