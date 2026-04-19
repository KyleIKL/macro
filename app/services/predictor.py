from pathlib import Path
import pickle

import pandas as pd
from statsmodels.tsa.arima.model import ARIMA

from app.storage.db import CrawlItem, SessionLocal


MODEL_DIR = Path(__file__).resolve().parent.parent / "trained_models"


def _series_from_db() -> pd.Series:
    session = SessionLocal()
    try:
        rows = session.query(CrawlItem).order_by(CrawlItem.fetched_at.asc()).all()
    finally:
        session.close()

    if not rows:
        return pd.Series([0.1, 0.12, 0.15, 0.11, 0.16, 0.18])

    values = []
    for r in rows:
        score = 0.0
        t = (r.value_text or "").lower()
        if any(k in t for k in ["衰退", "recession", "debt", "风险", "risk"]):
            score += 0.6
        if r.indicator_type in {"inflation", "labor"}:
            score += 0.3
        values.append(score + 0.1)
    return pd.Series(values)


def forecast_risk(horizon: int) -> tuple[str, str, list[float]]:
    model_files = list(MODEL_DIR.glob("*.pkl"))
    series = _series_from_db()

    if model_files:
        with open(model_files[0], "rb") as f:
            model = pickle.load(f)
        pred = model.forecast(steps=horizon)
        return (
            f"loaded:{model_files[0].name}",
            "已从同目录读取训练模型。建议放置 ARIMA/SARIMA 训练后的 pkl 文件。",
            [float(x) for x in pred],
        )

    # fallback ARIMA fit on-the-fly (声明支持 ARIMA/SARIMA)
    try:
        fit = ARIMA(series, order=(1, 1, 1)).fit()
        pred = fit.forecast(steps=horizon)
        return (
            "ARIMA(1,1,1)-fallback",
            "未检测到预训练模型，已临时使用 ARIMA。生产建议替换为已训练 ARIMA/SARIMA。",
            [float(x) for x in pred],
        )
    except Exception:
        baseline = [float(series.iloc[-1])] * horizon
        return (
            "baseline",
            "ARIMA 拟合失败，返回基线结果。建议提供训练好的 ARIMA/SARIMA 模型。",
            baseline,
        )
