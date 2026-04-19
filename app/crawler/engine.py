import random
import time
from datetime import datetime
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from app.storage.db import CrawlItem, SessionLocal

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/123.0 Safari/537.36",
]


def _request_with_anti_block(url: str, retries: int = 3) -> requests.Response:
    backoff = 1.2
    for i in range(retries):
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": f"{urlparse(url).scheme}://{urlparse(url).netloc}",
            "Cache-Control": "no-cache",
        }
        try:
            time.sleep(random.uniform(0.3, 1.1))
            resp = requests.get(url, headers=headers, timeout=15)
            if resp.status_code == 200:
                return resp
        except requests.RequestException:
            pass
        time.sleep(backoff**i)
    raise RuntimeError(f"failed to fetch: {url}")


def extract_macro_fields(url: str, html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title = (soup.title.string.strip() if soup.title and soup.title.string else "")[:500]

    text = " ".join(t.get_text(" ", strip=True) for t in soup.find_all(["h1", "h2", "p"]))
    text = text[:2000]

    indicator_type = "macro_news"
    lower = text.lower()
    if any(k in lower for k in ["cpi", "inflation", "通胀"]):
        indicator_type = "inflation"
    elif any(k in lower for k in ["gdp", "经济增长"]):
        indicator_type = "growth"
    elif any(k in lower for k in ["unemployment", "失业"]):
        indicator_type = "labor"

    return {
        "url": url,
        "title": title,
        "published_at": "",
        "country": "global",
        "indicator_type": indicator_type,
        "value_text": text,
        "source_site": urlparse(url).netloc,
        "fetched_at": datetime.utcnow(),
    }


def crawl_once(urls: list[str], max_pages_per_round: int = 5) -> int:
    saved = 0
    session = SessionLocal()
    try:
        for url in urls[:max_pages_per_round]:
            try:
                resp = _request_with_anti_block(url)
                row = extract_macro_fields(url, resp.text)
                session.add(CrawlItem(**row))
                saved += 1
            except Exception:
                continue
        session.commit()
    finally:
        session.close()
    return saved
