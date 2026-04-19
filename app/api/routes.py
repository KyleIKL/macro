from fastapi import APIRouter

from app.core.config import CrawlConfig
from app.models.schemas import PredictRequest, PredictResponse
from app.services.predictor import forecast_risk
from app.services.scheduler import get_config, update_config, start_scheduler, stop_scheduler, STATE
from app.storage.db import CrawlItem, SessionLocal


router = APIRouter(prefix="/api")


@router.get("/control/config")
def get_crawler_config():
    return get_config().model_dump()


@router.put("/control/config")
def set_crawler_config(cfg: CrawlConfig):
    updated = update_config(cfg)
    return {"ok": True, "config": updated.model_dump()}


@router.post("/control/start")
def start_crawler():
    return {"ok": start_scheduler(), "running": STATE.running}


@router.post("/control/stop")
def stop_crawler():
    return {"ok": stop_scheduler(), "running": STATE.running}


@router.get("/data/items")
def list_items(limit: int = 50):
    session = SessionLocal()
    try:
        rows = session.query(CrawlItem).order_by(CrawlItem.id.desc()).limit(min(limit, 200)).all()
        result = [
            {
                "id": r.id,
                "url": r.url,
                "title": r.title,
                "published_at": r.published_at,
                "country": r.country,
                "indicator_type": r.indicator_type,
                "value_text": r.value_text,
                "source_site": r.source_site,
                "fetched_at": r.fetched_at.isoformat(),
            }
            for r in rows
        ]
        return {"count": len(result), "items": result}
    finally:
        session.close()


@router.post("/predict/risk", response_model=PredictResponse)
def predict_risk(req: PredictRequest):
    model_used, notes, forecast = forecast_risk(req.horizon)
    return PredictResponse(model_used=model_used, notes=notes, forecast=forecast)
