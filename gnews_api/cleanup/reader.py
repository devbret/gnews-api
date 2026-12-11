import json
import logging
from pathlib import Path
from typing import Any, Dict, List

from gnews_api.cleanup.config import Config


def read_articles(config: Config, logger: logging.Logger) -> List[Dict[str, Any]]:
    input_path = Path(config.input_file)

    if not input_path.exists():
        logger.critical("Input file does not exist: %s", config.input_file)
        raise SystemExit(1)

    logger.info("Reading input file: %s", config.input_file)

    try:
        payload = json.loads(input_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        logger.critical("Input file is not valid JSON: %s", exc)
        raise SystemExit(1)

    articles = payload.get("articles") if isinstance(payload, dict) else payload
    if not isinstance(articles, list):
        logger.critical("No article list found in: %s", config.input_file)
        raise SystemExit(1)

    logger.info("Loaded %s article(s) from input file", len(articles))
    return articles
