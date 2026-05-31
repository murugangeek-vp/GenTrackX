from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from backend.app.infrastructure.mocks import MockObservability

router = APIRouter(prefix="", tags=["Observability"])

@router.get("/metrics", response_class=PlainTextResponse)
def get_metrics():
    """Serves Prometheus-style metrics for logging/monitoring telemetry scraper."""
    metrics = MockObservability.get_prometheus_metrics()
    
    lines = []
    for k, v in metrics.items():
        lines.append(f"# HELP {k} Simulated application metric value")
        lines.append(f"# TYPE {k} gauge")
        if isinstance(v, dict):
            for label, label_val in v.items():
                lines.append(f'{k}{{label="{label}"}} {label_val}')
        else:
            lines.append(f"{k} {v}")
            
    return "\n".join(lines)
