import logging
from pathlib import Path
from typing import Any, Dict, List

from gnews_api.cleanup.config import Config


def write_output(
    config: Config,
    logger: logging.Logger,
    articles: List[Dict[str, Any]],
) -> None:
    output_path = Path(config.output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Writing %s cleaned article(s) to: %s", len(articles), config.output_file)

    with output_path.open("w", encoding="utf-8") as file:
        for idx, article in enumerate(articles, start=1):
            file.write(f"{article.get('title') or ''}\n")
            file.write(f"{article.get('source') or ''}\n")
            file.write(f"{article.get('content') or ''}\n")

            if idx < len(articles):
                file.write("\n")
