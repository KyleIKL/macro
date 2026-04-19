from pydantic import BaseModel, Field


class CrawlConfig(BaseModel):
    urls: list[str] = Field(default_factory=lambda: ["https://www.stats.gov.cn"]) 
    interval_seconds: int = Field(default=900, ge=60, le=86400)
    auto_crawl: bool = False
    max_pages_per_round: int = Field(default=5, ge=1, le=100)


DEFAULT_FIELDS = [
    "url",
    "title",
    "published_at",
    "country",
    "indicator_type",
    "value_text",
    "source_site",
    "fetched_at",
]
