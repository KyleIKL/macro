from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.storage.db import init_db


app = FastAPI(title="Macro Risk Prediction Platform")
app.include_router(router)
init_db()


@app.get("/", response_class=HTMLResponse)
def index():
    html_path = Path(__file__).resolve().parent / "web" / "index.html"
    return html_path.read_text(encoding="utf-8")


app.mount("/web", StaticFiles(directory=str(Path(__file__).resolve().parent / "web")), name="web")
