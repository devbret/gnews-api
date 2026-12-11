import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set

import requests

from gnews_api.fetch.articles import normalize_article
from gnews_api.fetch.client import AuthError, fetch_news
from gnews_api.fetch.config import Config


@dataclass(frozen=True)
class RunResult:
    articles: List[Dict[str, Any]]
    status: str


def collect_articles(
    session: requests.Session,
    config: Config,
    logger: logging.Logger,
) -> RunResult:
    seen_by_url: Dict[str, Dict[str, Any]] = {}
    collected: List[Dict[str, Any]] = []
    status = "completed"

    try:
        for keyword in config.keywords:
            label = keyword or config.category or "top-headlines"
            logger.info("--- Fetching articles for: '%s' ---", label)

            seen_for_keyword: Set[str] = set()
            total_available: Optional[int] = None
            received = 0
            page_size = 0

            for page in range(1, config.pages + 1):
                data = fetch_news(session, config, logger, keyword, page)
                if not data:
                    continue

                articles = data.get("articles", []) or []
                logger.info(
                    "Received %s articles for kw='%s', page=%s",
                    len(articles),
                    label,
                    page,
                )

                if not articles:
                    logger.info("No articles left for '%s' after page %s", label, page)
                    break

                fresh = 0
                for raw_article in articles:
                    article = normalize_article(raw_article)
                    url = (article.get("url") or "").strip()

                    if not url:
                        continue

                    if url not in seen_for_keyword:
                        seen_for_keyword.add(url)
                        fresh += 1

                    existing = seen_by_url.get(url)
                    if existing is not None:
                        if label not in existing["keywords"]:
                            existing["keywords"].append(label)
                        continue

                    article["keywords"] = [label]
                    seen_by_url[url] = article
                    collected.append(article)

                received += len(articles)

                raw_total = data.get("totalArticles")
                if isinstance(raw_total, int):
                    total_available = raw_total

                if len(articles) > page_size:
                    if page_size == 0 and len(articles) < config.max_per_page:
                        logger.info(
                            "API returned %s of the %s articles requested, "
                            "paging '%s' in blocks of %s",
                            len(articles),
                            config.max_per_page,
                            label,
                            len(articles),
                        )
                    page_size = len(articles)

                if total_available is not None and received >= total_available:
                    logger.info(
                        "Reached all %s article(s) reported for '%s'",
                        total_available,
                        label,
                    )
                    break

                if len(articles) < page_size:
                    logger.info("Last page reached for '%s' at page %s", label, page)
                    break

                if fresh == 0:
                    logger.info(
                        "Page %s for '%s' repeated earlier results, stopping "
                        "(this plan may not support the 'page' parameter)",
                        page,
                        label,
                    )
                    break

                time.sleep(config.page_delay_sec)

            time.sleep(config.keyword_delay_sec)

    except AuthError as exc:
        logger.critical("Aborting run, GNews rejected the request: %s", exc)
        status = "auth_failed"
    except KeyboardInterrupt:
        logger.warning(
            "Interrupted, keeping %s article(s) collected so far", len(collected)
        )
        status = "interrupted"

    return RunResult(articles=collected, status=status)
