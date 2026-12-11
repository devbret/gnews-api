import time
from datetime import datetime, timezone

from gnews_api.fetch.client import build_session
from gnews_api.fetch.collector import collect_articles
from gnews_api.fetch.config import load_config
from gnews_api.fetch.output import write_articles, write_json
from gnews_api.logging_setup import setup_logging


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def main() -> None:
    config = load_config()
    logger = setup_logging("gnews_fetcher", config.log_file)

    if not config.api_key:
        logger.critical("GNEWS_API_KEY is missing (check your .env).")
        raise SystemExit(1)

    run_started = utc_now_iso()
    logger.info("=== GNews Keyword Fetch Started ===")
    logger.info("Run started (UTC): %s", run_started)
    logger.info("Endpoint: %s", config.endpoint)
    logger.info("Keywords: %s", [k for k in config.keywords if k])
    logger.info(
        "Lang=%s, Country=%s, Pages=%s, Max/pg=%s",
        config.lang,
        config.country,
        config.pages,
        config.max_per_page,
    )

    script_start = time.perf_counter()

    with build_session() as session:
        result = collect_articles(session, config, logger)

    finished = utc_now_iso()
    duration = time.perf_counter() - script_start

    write_json(config, logger, result.articles, run_started, finished, result.status)
    write_articles(config, logger, result.articles, finished)

    if result.status == "completed":
        logger.info("=== GNews Keyword Fetch Complete in %.2f seconds ===", duration)
    else:
        logger.warning(
            "=== GNews Keyword Fetch ended early (%s) after %.2f seconds ===",
            result.status,
            duration,
        )
        raise SystemExit(130 if result.status == "interrupted" else 1)
