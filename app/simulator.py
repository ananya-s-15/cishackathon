from __future__ import annotations

from datetime import UTC, datetime, timedelta
from random import Random

PROVIDERS = {
    "aws": {"display_name": "AWS", "region": "us-east-1"},
    "azure": {"display_name": "Azure", "region": "eastus"},
    "gcp": {"display_name": "GCP", "region": "us-central1"},
}

BASELINE = {
    "aws": {"cpu": 42, "memory": 58, "requests": 1450, "latency_ms": 160, "error_rate": 0.9, "cost_usd": 32},
    "azure": {"cpu": 38, "memory": 52, "requests": 1320, "latency_ms": 180, "error_rate": 1.1, "cost_usd": 29},
    "gcp": {"cpu": 35, "memory": 49, "requests": 1260, "latency_ms": 140, "error_rate": 0.8, "cost_usd": 27},
}


def _bounded(value: float, low: float, high: float) -> float:
    return round(max(low, min(high, value)), 2)


def _build_series(provider: str, points: int) -> list[dict]:
    rng = Random()
    baseline = BASELINE[provider]
    start = datetime.now(UTC) - timedelta(minutes=5 * (points - 1))
    series = []

    for index in range(points):
        # Add trend + jitter so each line looks realistic.
        trend = (index - points / 2) * 0.12
        cpu = _bounded(baseline["cpu"] + trend + rng.uniform(-9, 9), 5, 99)
        memory = _bounded(baseline["memory"] + trend * 0.8 + rng.uniform(-7, 7), 8, 99)
        requests = int(max(120, baseline["requests"] + (index * 7) + rng.uniform(-140, 140)))
        latency_ms = _bounded(baseline["latency_ms"] + rng.uniform(-26, 26) - trend * 1.8, 45, 600)
        error_rate = _bounded(baseline["error_rate"] + rng.uniform(-0.45, 0.55), 0.05, 8.0)
        cost_usd = _bounded(baseline["cost_usd"] + (index * 0.08) + rng.uniform(-2.2, 2.2), 1, 250)

        series.append(
            {
                "timestamp": (start + timedelta(minutes=5 * index)).isoformat(),
                "cpu": cpu,
                "memory": memory,
                "requests": requests,
                "latency_ms": latency_ms,
                "error_rate": error_rate,
                "cost_usd": cost_usd,
            }
        )

    return series


def generate_provider_metrics(provider: str, points: int = 24) -> dict:
    key = provider.lower()
    if key not in PROVIDERS:
        raise ValueError(f"Unknown provider '{provider}'. Use aws, azure, or gcp.")

    info = PROVIDERS[key]
    series = _build_series(key, points)
    latest = {k: v for k, v in series[-1].items() if k != "timestamp"}

    return {
        "provider": key,
        "display_name": info["display_name"],
        "region": info["region"],
        "latest": latest,
        "series": series,
    }


def generate_dashboard(points: int = 24) -> dict:
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "points": points,
        "providers": [generate_provider_metrics(provider, points) for provider in PROVIDERS],
    }