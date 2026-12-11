import logging
import time
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from gnews_api.fetch.config import Config


class AuthError(Exception):
    pass


def build_session() -> requests.Session:
    retry = Retry(
        total=5,
        read=5,
        connect=5,
        backoff_factor=0.7,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)

    session = requests.Session()
    session.headers.update({"User-Agent": "GNewsFetcher/1.0"})
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def fetch_news(
    session: requests.Session,
    config: Config,
    logger: logging.Logger,
    keyword: str,
    page: int,
) -> Optional[Dict[str, Any]]:
    url = f"{config.base_url.rstrip('/')}/{config.endpoint}"
    params: Dict[str, Any] = {
        "lang": config.lang,
        "country": config.country,
        "max": config.max_per_page,
        "page": page,
        "apikey": config.api_key,
        "expand": "content",
    }
    if keyword:
        params["q"] = keyword
    if config.endpoint == "top-headlines" and config.category:
        params["category"] = config.category

    call_start = time.perf_counter()
    logger.info("API call started for keyword='%s', page=%s", keyword, page)

    try:
        resp = session.get(url, params=params, timeout=config.timeout_sec)

        try:
            body = resp.json()
        except ValueError:
            body = None

        if resp.status_code in (401, 403):
            api_err = body.get("errors") if isinstance(body, dict) else None
            raise AuthError(f"HTTP {resp.status_code} {api_err or resp.text[:200]}")

        if resp.status_code != 200:
            api_err = body.get("errors") if isinstance(body, dict) else None
            raise requests.HTTPError(
                f"HTTP {resp.status_code} {api_err or resp.text[:200]}"
            )

        duration = time.perf_counter() - call_start
        logger.info(
            "API call completed for keyword='%s', page=%s in %.2fs",
            keyword,
            page,
            duration,
        )
        return body

    except requests.RequestException as exc:
        message = str(exc)
        if config.api_key:
            message = message.replace(config.api_key, "***")
        logger.error("ERROR for keyword='%s', page=%s: %s", keyword, page, message)
        return None
