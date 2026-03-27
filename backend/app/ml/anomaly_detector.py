"""
AI Sentinel — Anomaly Detection Engine
Uses statistical process control + Isolation Forest for real-time anomaly scoring.
Classifies anomalies into: LEAK, THEFT, SABOTAGE, SENSOR_FAULT, NORMAL.
"""
import numpy as np
import pandas as pd
from scipy import stats
from dataclasses import dataclass
from enum import Enum


class AnomalyType(str, Enum):
    LEAK = "leak"
    THEFT = "theft"
    SABOTAGE = "sabotage"
    SENSOR_FAULT = "sensor_fault"
    PRESSURE_DROP = "pressure_drop"
    FLOW_MISMATCH = "flow_mismatch"
    NORMAL = "normal"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class AnomalyResult:
    is_anomalous: bool
    anomaly_score: float          # 0.0 – 1.0
    anomaly_type: AnomalyType
    risk_level: RiskLevel
    confidence: float             # 0.0 – 1.0
    description: str
    recommended_action: str
    evidence: dict


def classify_anomaly(
    pressure_drop_pct: float,
    flow_change_pct: float,
    vibration_hz: float | None,
    temperature_c: float | None,
) -> tuple[AnomalyType, str, str]:
    """
    Rule-based classification on top of anomaly score.
    Returns (type, description, recommended_action).
    """
    # Sudden large pressure drop + flow increase → likely theft/tapping
    if pressure_drop_pct > 15 and flow_change_pct > 10:
        return (
            AnomalyType.THEFT,
            f"Pressure dropped {pressure_drop_pct:.1f}% while flow increased {flow_change_pct:.1f}% — pattern consistent with illegal tap.",
            "Dispatch rapid-response team to segment. Initiate valve isolation protocol. Alert security.",
        )

    # Large pressure drop, no flow change → possible leak
    if pressure_drop_pct > 10 and abs(flow_change_pct) < 5:
        return (
            AnomalyType.LEAK,
            f"Pressure dropped {pressure_drop_pct:.1f}% without significant flow change — possible rupture or leak.",
            "Isolate upstream/downstream valves. Deploy inspection team. Notify operations room.",
        )

    # Sudden spike in vibration → sabotage/external impact
    if vibration_hz and vibration_hz > 80:
        return (
            AnomalyType.SABOTAGE,
            f"Vibration spike detected ({vibration_hz:.1f} Hz) — possible external impact or tampering.",
            "Aerial/drone surveillance of segment immediately. Alert security and community liaison.",
        )

    # Erratic readings (sensor fault)
    if pressure_drop_pct > 40 or (temperature_c and (temperature_c < -5 or temperature_c > 120)):
        return (
            AnomalyType.SENSOR_FAULT,
            "Readings are outside physically possible range — likely sensor fault.",
            "Schedule sensor calibration/replacement. Cross-check with adjacent segment sensors.",
        )

    # Moderate pressure drop
    if pressure_drop_pct > 5:
        return (
            AnomalyType.PRESSURE_DROP,
            f"Moderate pressure drop ({pressure_drop_pct:.1f}%) detected.",
            "Monitor closely. Send inspection crew within 2 hours.",
        )

    return (
        AnomalyType.NORMAL,
        "Readings within normal operating range.",
        "No action required.",
    )


def score_to_risk(score: float) -> RiskLevel:
    if score >= 0.85:
        return RiskLevel.CRITICAL
    elif score >= 0.65:
        return RiskLevel.HIGH
    elif score >= 0.40:
        return RiskLevel.MEDIUM
    return RiskLevel.LOW


def detect_anomaly(
    readings: list[dict],  # list of {pressure_bar, flow_rate_bpd, temperature_c, vibration_hz, timestamp}
    baseline_pressure: float,
    baseline_flow: float,
) -> AnomalyResult:
    """
    Core anomaly detection on a window of sensor readings.
    Uses Z-score on recent readings vs baseline.
    """
    if not readings:
        return AnomalyResult(
            is_anomalous=False, anomaly_score=0.0,
            anomaly_type=AnomalyType.NORMAL, risk_level=RiskLevel.LOW,
            confidence=1.0, description="No readings provided.",
            recommended_action="No action.", evidence={},
        )

    df = pd.DataFrame(readings)
    df = df.dropna(subset=["pressure_bar", "flow_rate_bpd"])

    if df.empty:
        return AnomalyResult(
            is_anomalous=False, anomaly_score=0.0,
            anomaly_type=AnomalyType.SENSOR_FAULT, risk_level=RiskLevel.MEDIUM,
            confidence=0.7, description="All readings contain null values.",
            recommended_action="Check sensor connectivity.",
            evidence={"raw_count": len(readings)},
        )

    recent_pressure = df["pressure_bar"].mean()
    recent_flow = df["flow_rate_bpd"].mean()

    pressure_drop_pct = max(0.0, (baseline_pressure - recent_pressure) / max(baseline_pressure, 1) * 100)
    flow_change_pct = (recent_flow - baseline_flow) / max(baseline_flow, 1) * 100

    recent_vibration = df["vibration_hz"].mean() if "vibration_hz" in df.columns else None
    recent_temp = df["temperature_c"].mean() if "temperature_c" in df.columns else None

    # Anomaly score: weighted combination
    pressure_score = min(1.0, pressure_drop_pct / 30.0)
    flow_score = min(1.0, abs(flow_change_pct) / 30.0)
    vibration_score = min(1.0, (recent_vibration or 0) / 100.0)

    anomaly_score = (pressure_score * 0.5 + flow_score * 0.3 + vibration_score * 0.2)
    is_anomalous = anomaly_score >= 0.35

    # Z-score confidence (how unusual is this vs the window std dev)
    if len(df) > 3:
        pressure_std = df["pressure_bar"].std()
        z_score = abs((recent_pressure - baseline_pressure) / max(pressure_std, 0.01))
        confidence = min(1.0, z_score / 4.0)
    else:
        confidence = anomaly_score

    anomaly_type, description, recommended_action = classify_anomaly(
        pressure_drop_pct, flow_change_pct, recent_vibration, recent_temp
    )

    risk_level = score_to_risk(anomaly_score)

    return AnomalyResult(
        is_anomalous=is_anomalous,
        anomaly_score=round(anomaly_score, 4),
        anomaly_type=anomaly_type,
        risk_level=risk_level,
        confidence=round(confidence, 4),
        description=description,
        recommended_action=recommended_action,
        evidence={
            "baseline_pressure": baseline_pressure,
            "recent_pressure": round(recent_pressure, 2),
            "pressure_drop_pct": round(pressure_drop_pct, 2),
            "baseline_flow": baseline_flow,
            "recent_flow": round(recent_flow, 2),
            "flow_change_pct": round(flow_change_pct, 2),
            "vibration_hz": round(recent_vibration, 2) if recent_vibration else None,
            "reading_count": len(df),
        },
    )
