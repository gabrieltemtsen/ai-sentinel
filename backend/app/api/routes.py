from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from datetime import datetime, timedelta
import random
import json

from app.ml.anomaly_detector import detect_anomaly, AnomalyType, RiskLevel
from app.services.synthetic_data import (
    PIPELINE_SEGMENTS,
    generate_historical_readings,
    generate_anomaly_reading,
    generate_normal_reading,
    get_all_segments_with_risk,
)

router = APIRouter()


# ── Segments ──────────────────────────────────────────────────────────────────

@router.get("/segments")
def list_segments():
    """Return all pipeline segments with current risk levels."""
    return get_all_segments_with_risk()


@router.get("/segments/{code}")
def get_segment(code: str):
    seg = next((s for s in PIPELINE_SEGMENTS if s["code"] == code), None)
    if not seg:
        raise HTTPException(status_code=404, detail="Segment not found")
    return seg


@router.get("/segments/{code}/readings")
def get_readings(code: str, hours: int = Query(default=6, le=72)):
    """Return historical sensor readings for a segment."""
    seg = next((s for s in PIPELINE_SEGMENTS if s["code"] == code), None)
    if not seg:
        raise HTTPException(status_code=404, detail="Segment not found")
    return generate_historical_readings(code, hours=hours)


# ── Anomaly Detection ─────────────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    segment_code: str
    readings: list[dict]


@router.post("/analyze")
def analyze_segment(req: AnalyzeRequest):
    """Run anomaly detection on a set of readings."""
    seg = next((s for s in PIPELINE_SEGMENTS if s["code"] == req.segment_code), None)
    if not seg:
        raise HTTPException(status_code=404, detail="Segment not found")

    result = detect_anomaly(
        readings=req.readings,
        baseline_pressure=seg["baseline_pressure"],
        baseline_flow=seg["baseline_flow"],
    )

    return {
        "segment_code": req.segment_code,
        "is_anomalous": result.is_anomalous,
        "anomaly_score": result.anomaly_score,
        "anomaly_type": result.anomaly_type,
        "risk_level": result.risk_level,
        "confidence": result.confidence,
        "description": result.description,
        "recommended_action": result.recommended_action,
        "evidence": result.evidence,
        "analyzed_at": datetime.utcnow().isoformat(),
    }


@router.get("/analyze/{code}/live")
def analyze_live(code: str):
    """
    Analyze latest synthetic readings for a segment (simulates live SCADA data).
    Randomly injects anomalies for demo purposes.
    """
    seg = next((s for s in PIPELINE_SEGMENTS if s["code"] == code), None)
    if not seg:
        raise HTTPException(status_code=404, detail="Segment not found")

    now = datetime.utcnow()
    inject = random.random() < 0.3  # 30% chance of anomaly for demo

    readings = []
    for i in range(12):  # last 12 readings (1 hour)
        ts = now - timedelta(minutes=i * 5)
        if inject and i < 4:
            anomaly_type = random.choice(["theft", "leak", "sabotage"])
            r = generate_anomaly_reading(seg["baseline_pressure"], seg["baseline_flow"], ts, anomaly_type)
        else:
            r = generate_normal_reading(seg["baseline_pressure"], seg["baseline_flow"], ts)
        readings.append(r)

    result = detect_anomaly(
        readings=readings,
        baseline_pressure=seg["baseline_pressure"],
        baseline_flow=seg["baseline_flow"],
    )

    return {
        "segment_code": code,
        "segment_name": seg["name"],
        "is_anomalous": result.is_anomalous,
        "anomaly_score": result.anomaly_score,
        "anomaly_type": result.anomaly_type,
        "risk_level": result.risk_level,
        "confidence": result.confidence,
        "description": result.description,
        "recommended_action": result.recommended_action,
        "evidence": result.evidence,
        "readings": readings[:6],
        "analyzed_at": now.isoformat(),
    }


# ── Alerts ────────────────────────────────────────────────────────────────────

@router.get("/alerts")
def list_alerts(limit: int = Query(default=20, le=100)):
    """Return synthetic active alerts for all segments."""
    alerts = []
    risk_types = [
        ("theft", "high", 0.82, "Illegal tap suspected — pressure/flow divergence"),
        ("leak", "critical", 0.91, "Pressure collapse — possible rupture"),
        ("sabotage", "critical", 0.95, "Vibration spike — external impact detected"),
        ("pressure_drop", "medium", 0.61, "Gradual pressure decline — schedule inspection"),
        ("sensor_fault", "low", 0.42, "Sensor readings outside plausible range"),
    ]

    segs = random.sample(PIPELINE_SEGMENTS, min(limit, len(PIPELINE_SEGMENTS)))

    for i, seg in enumerate(segs):
        atype, risk, conf, desc = random.choice(risk_types)
        created_at = datetime.utcnow() - timedelta(minutes=random.randint(0, 180))
        alerts.append({
            "id": f"ALT-{1000 + i}",
            "segment_code": seg["code"],
            "segment_name": seg["name"],
            "anomaly_type": atype,
            "risk_level": risk,
            "confidence": conf,
            "description": desc,
            "recommended_action": "Dispatch field team. Monitor closely.",
            "status": random.choice(["open", "open", "acknowledged", "dispatched"]),
            "created_at": created_at.isoformat(),
            "lat": (seg["lat_start"] + seg["lat_end"]) / 2,
            "lon": (seg["lon_start"] + seg["lon_end"]) / 2,
        })

    return sorted(alerts, key=lambda a: a["created_at"], reverse=True)


# ── Dashboard Stats ───────────────────────────────────────────────────────────

@router.get("/dashboard/stats")
def dashboard_stats():
    """High-level KPIs for the command dashboard."""
    return {
        "total_segments": len(PIPELINE_SEGMENTS),
        "segments_at_risk": random.randint(2, 4),
        "active_alerts": random.randint(3, 8),
        "alerts_resolved_today": random.randint(1, 5),
        "estimated_loss_bpd": random.randint(12000, 45000),
        "ml_detections_today": random.randint(8, 22),
        "false_positive_rate": round(random.uniform(0.05, 0.12), 2),
        "uptime_pct": 99.4,
        "last_updated": datetime.utcnow().isoformat(),
    }


# ── Report Generator ──────────────────────────────────────────────────────────

@router.get("/reports/generate/{alert_id}")
def generate_report(alert_id: str):
    """Auto-generate NUPRC-ready incident report for an alert."""
    seg = random.choice(PIPELINE_SEGMENTS)
    anomaly_type = random.choice(["theft", "leak", "sabotage"])
    now = datetime.utcnow()

    return {
        "report_id": f"RPT-{alert_id}",
        "prepared_for": "Nigerian Upstream Petroleum Regulatory Commission (NUPRC)",
        "prepared_by": "AI Sentinel — Automated Reporting System",
        "report_date": now.strftime("%d %B %Y"),
        "incident": {
            "type": anomaly_type.upper(),
            "segment": seg["name"],
            "segment_code": seg["code"],
            "detected_at": (now - timedelta(minutes=45)).isoformat(),
            "reported_at": now.isoformat(),
            "location": f"Between {seg['start_point'] or 'Start'} and {seg['end_point'] or 'End'}",
            "coordinates": {"lat": (seg["lat_start"] + seg["lat_end"]) / 2, "lon": (seg["lon_start"] + seg["lon_end"]) / 2},
        },
        "technical_summary": {
            "pressure_at_detection": round(seg["baseline_pressure"] * 0.78, 1),
            "baseline_pressure": seg["baseline_pressure"],
            "flow_deviation_pct": round(random.uniform(12, 28), 1),
            "ml_confidence": round(random.uniform(0.82, 0.96), 2),
            "anomaly_score": round(random.uniform(0.70, 0.95), 3),
        },
        "actions_taken": [
            "AI system auto-flagged anomaly",
            "Segment marked HIGH risk on command dashboard",
            "Rapid response team notified via automated alert",
            "Upstream/downstream valve isolation protocol initiated",
        ],
        "regulatory_refs": ["Petroleum Industry Act 2021 — Section 267", "NUPRC Pipeline Safety Standards (2022)"],
        "ai_generated": True,
        "requires_human_review": True,
    }
