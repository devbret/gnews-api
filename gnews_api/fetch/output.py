import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from gnews_api.fetch.config import Config


def write_json(
    config: Config,
    logger: logging.Logger,
    articles: List[Dict[str, Any]],
    started: str,
    finished: str,
    status: str,
) -> None:
    json_path = Path(config.json_file)
    json_path.parent.mkdir(parents=True, exist_ok=True)

    run_meta: Dict[str, Any] = {
        "started": started,
        "finished": finished,
        "status": status,
        "endpoint": config.endpoint,
        "lang": config.lang,
        "country": config.country,
        "keywords": [k for k in config.keywords if k],
        "total_articles": len(articles),
    }
    if config.endpoint == "top-headlines":
        run_meta["category"] = config.category or "general"

    payload = {"run": run_meta, "articles": articles}

    tmp_path = json_path.with_name(json_path.name + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, json_path)

    logger.info("Wrote %s articles to: %s", len(articles), config.json_file)


def write_articles(
    config: Config,
    logger: logging.Logger,
    articles: List[Dict[str, Any]],
    finished: str,
) -> None:
    Path(config.output_file).parent.mkdir(parents=True, exist_ok=True)

    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for article in articles:
        label = str((article.get("keywords") or ["unknown"])[0])
        grouped.setdefault(label, []).append(article)

    with open(config.output_file, "w", encoding="utf-8") as f:
        f.write(f"GNews Fetch Run - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Language: {config.lang} | Country: {config.country}\n")
        if config.endpoint == "top-headlines":
            f.write(
                f"Endpoint: top-headlines | Category: {config.category or 'general'}\n"
            )
        keywords_line = ", ".join(k for k in config.keywords if k)
        if keywords_line:
            f.write(f"Keywords: {keywords_line}\n")
        f.write("=" * 60 + "\n\n")

        for label, group in grouped.items():
            f.write(f"\n### Keyword: {label}\n")
            f.write("-" * 60 + "\n")

            for article in group:
                f.write(f"Title: {article['title']}\n")
                f.write(f"Source: {article['source']}\n")
                f.write(f"Published: {article['publishedAt']}\n")
                f.write(f"URL: {article['url']}\n")

                if article["description"]:
                    f.write(f"Description: {article['description']}\n")
                if article["content"]:
                    f.write(f"Content: {article['content']}\n")

                f.write("-" * 60 + "\n")

        f.write(f"\nRun Finished: {finished}\n")
        f.write(f"Total Articles Written: {len(articles)}\n")

    logger.info("Wrote %s articles to: %s", len(articles), config.output_file)
