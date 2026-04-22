from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .models import DashboardResponse, ProviderMetrics
from .simulator import generate_dashboard, generate_provider_metrics

app = FastAPI(title="Multi-Cloud Metrics Simulator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/metrics", response_model=DashboardResponse)
def get_metrics(points: int = Query(default=24, ge=6, le=96)):
    return generate_dashboard(points=points)


@app.get("/api/metrics/{provider}", response_model=ProviderMetrics)
def get_provider_metrics(provider: str, points: int = Query(default=24, ge=6, le=96)):
    try:
        return generate_provider_metrics(provider=provider, points=points)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
