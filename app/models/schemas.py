from pydantic import BaseModel, Field


class CrawlItemOut(BaseModel):
    id: int
    url: str
    title: str
    published_at: str
    country: str
    indicator_type: str
    value_text: str
    source_site: str
    fetched_at: str


class PredictRequest(BaseModel):
    horizon: int = Field(default=7, ge=1, le=60)


class PredictResponse(BaseModel):
    model_used: str
    notes: str
    forecast: list[float]
