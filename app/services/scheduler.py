import threading
import time
from dataclasses import dataclass, field

from app.core.config import CrawlConfig
from app.crawler.engine import crawl_once


@dataclass
class CrawlState:
    config: CrawlConfig = field(default_factory=CrawlConfig)
    running: bool = False
    last_saved_count: int = 0


STATE = CrawlState()
_LOCK = threading.Lock()
_THREAD: threading.Thread | None = None


def update_config(new_config: CrawlConfig) -> CrawlConfig:
    with _LOCK:
        STATE.config = new_config
    return STATE.config


def get_config() -> CrawlConfig:
    with _LOCK:
        return STATE.config


def _loop() -> None:
    while STATE.running:
        cfg = get_config()
        STATE.last_saved_count = crawl_once(cfg.urls, cfg.max_pages_per_round)
        for _ in range(cfg.interval_seconds):
            if not STATE.running:
                return
            time.sleep(1)


def start_scheduler() -> bool:
    global _THREAD
    if STATE.running:
        return False
    STATE.running = True
    _THREAD = threading.Thread(target=_loop, daemon=True)
    _THREAD.start()
    return True


def stop_scheduler() -> bool:
    if not STATE.running:
        return False
    STATE.running = False
    return True
