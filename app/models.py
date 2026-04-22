from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class MetricSnapshot(BaseModel):
    cpu: float = Field(..., ge=0, le=100)
    memory: float = Field(..., ge=0, le=100)
    requests: int = Field(..., ge=0)
    latency_ms: float = Field(..., ge=0)
    error_rate: float = Field(..., ge=0, le=100)
    cost_usd: float = Field(..., ge=0)


class MetricPoint(MetricSnapshot):
    timestamp: str


class ProviderMetrics(BaseModel):
    provider: str
    display_name: str
    region: str
    latest: MetricSnapshot
    series: List[MetricPoint]


class DashboardResponse(BaseModel):
    generated_at: str
    points: int
    providers: List[ProviderMetrics]
