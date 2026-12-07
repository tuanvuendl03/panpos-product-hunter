# -*- coding: utf-8 -*-
"""FastAPI Web Application for Laos Ads Intelligence & Product DNA MVP."""

import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from laos_ads.web.routes.dashboard import router as dashboard_router
from laos_ads.web.routes.products import router as products_router
from laos_ads.web.routes.test_queue import router as queue_router
from laos_ads.web.routes.test_batches import router as batches_router
from laos_ads.web.routes.winners import router as winners_router
from laos_ads.web.routes.pancake import router as pancake_router
from laos_ads.web.routes.analytics import router as analytics_router

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="🇱🇦 Laos Ads Intelligence & Product DNA",
    description="Internal Operations Web MVP for Product Selection, Risk Auditing, and Meta Ads Testing",
    version="3.0.0"
)

# CORS configuration for local operations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all API Routers
app.include_router(dashboard_router)
app.include_router(products_router)
app.include_router(queue_router)
app.include_router(batches_router)
app.include_router(winners_router)
app.include_router(pancake_router)
app.include_router(analytics_router)

# Mount Static Files
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index():
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {
        "status": "online",
        "message": "Laos Ads Intelligence Web API is running. Frontend static files not found.",
        "api_docs": "/docs"
    }


def start_server(host: str = "127.0.0.1", port: int = 8000):
    import uvicorn
    print(f"\n=======================================================")
    print(f"  🇱🇦 LAOS ADS INTELLIGENCE & PRODUCT DNA WEB MVP")
    print(f"  URL: http://{host}:{port}")
    print(f"  API Docs: http://{host}:{port}/docs")
    print(f"  Verdict: B — Promising but insufficient evidence")
    print(f"=======================================================\n")
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_server()
