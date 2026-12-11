import os
from dataclasses import dataclass
from typing import List

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    api_key: str
    base_url: str
    endpoint: str
    category: str
    keywords: List[str]
    lang: str
    country: str
    max_per_page: int
    pages: int
    json_file: str
    output_file: str
    log_file: str
    timeout_sec: int
    page_delay_sec: float
    keyword_delay_sec: float


def _env_int(name: str, default: int, minimum: int) -> int:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        raise SystemExit(f"Config error: {name} must be an integer, got {raw!r}.")
    if value < minimum:
        raise SystemExit(f"Config error: {name} must be >= {minimum}, got {value}.")
    return value


def _env_float(name: str, default: float, minimum: float) -> float:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        raise SystemExit(f"Config error: {name} must be a number, got {raw!r}.")
    if value < minimum:
        raise SystemExit(f"Config error: {name} must be >= {minimum}, got {value}.")
    return value


def load_config() -> Config:
    load_dotenv()

    api_key = os.getenv("GNEWS_API_KEY", "").strip()
    base_url = os.getenv("GNEWS_BASE_URL", "https://gnews.io/api/v4").strip()

    endpoint = (os.getenv("GNEWS_ENDPOINT") or "search").strip() or "search"
    if endpoint not in ("search", "top-headlines"):
        raise SystemExit(
            f"Config error: GNEWS_ENDPOINT must be 'search' or 'top-headlines', "
            f"got {endpoint!r}."
        )
    category = (os.getenv("GNEWS_CATEGORY") or "").strip()

    env_keywords = os.getenv("GNEWS_KEYWORDS")
    keywords = (
        [k.strip() for k in env_keywords.split(",") if k.strip()]
        if env_keywords
        else []
    )
    if not keywords:
        keywords = [""] if endpoint == "top-headlines" else ["news"]

    lang = os.getenv("GNEWS_LANG", "en").strip()
    country = os.getenv("GNEWS_COUNTRY", "us").strip()
    max_per_page = _env_int("GNEWS_MAX", 100, minimum=1)
    pages = _env_int("GNEWS_PAGES", 1, minimum=1)
    json_file = os.getenv("GNEWS_JSON", "gnews_results.json").strip()
    output_file = os.getenv("GNEWS_OUT", "gnews_results.txt").strip()
    log_file = os.getenv("GNEWS_LOG", "gnews_log.txt").strip()
    timeout_sec = _env_int("GNEWS_TIMEOUT", 15, minimum=1)
    page_delay_sec = _env_float("GNEWS_PAGE_DELAY", 0.3, minimum=0.0)
    keyword_delay_sec = _env_float("GNEWS_KEYWORD_DELAY", 0.5, minimum=0.0)

    return Config(
        api_key=api_key,
        base_url=base_url,
        endpoint=endpoint,
        category=category,
        keywords=keywords,
        lang=lang,
        country=country,
        max_per_page=max_per_page,
        pages=pages,
        json_file=json_file,
        output_file=output_file,
        log_file=log_file,
        timeout_sec=timeout_sec,
        page_delay_sec=page_delay_sec,
        keyword_delay_sec=keyword_delay_sec,
    )
