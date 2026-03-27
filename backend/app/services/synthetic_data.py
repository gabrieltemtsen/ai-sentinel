"""
Synthetic pipeline data generator — mimics real SCADA readings across 
Nigeria's common pipeline corridors (Trans Niger Pipeline, Nembe Creek Trunk Line, etc.)
"""
import random
import uuid
from datetime import datetime, timedelta


PIPELINE_SEGMENTS = [
    {"code": "TNP-001", "name": "Trans Niger Pipeline — Ogoni to Bonny", "lat_start": 4.85, "lon_start": 7.35, "lat_end": 4.44, "lon_end": 7.16, "length_km": 67, "baseline_pressure": 48.0, "baseline_flow": 180000},
    {"code": "TNP-002", "name": "Trans Niger Pipeline — Eleme Junction", "lat_start": 4.80, "lon_start": 7.20, "lat_end": 4.75, "lon_end": 7.10, "length_km": 22, "baseline_pressure": 44.0, "baseline_flow": 160000},
    {"code": "NCTL-001", "name": "Nembe Creek Trunk Line — Okoroba", "lat_start": 4.40, "lon_start": 6.10, "lat_end": 4.60, "lon_end": 6.25, "length_km": 97, "baseline_pressure": 52.0, "baseline_flow": 210000},
    {"code": "NCTL-002", "name": "Nembe Creek Trunk Line — Brass Terminal", "lat_start": 4.60, "lon_start": 6.25, "lat_end": 4.31, "lon_end": 6.24, "length_km": 38, "baseline_pressure": 38.0, "baseline_flow": 190000},
    {"code": "RAP-001", "name": "Ramos Pipeline — Warri to Escravos", "lat_start": 5.52, "lon_start": 5.75, "lat_end": 5.58, "lon_end": 5.20, "length_km": 55, "baseline_pressure": 36.0, "baseline_flow": 120000},
    {"code": "OGTL-001", "name": "Oguta — Kwale Trunk Line", "lat_start": 5.71, "lon_start": 6.79, "lat_end": 5.81, "lon_end": 6.63, "length_km": 31, "baseline_pressure": 30.0, "baseline_flow": 90000},
    {"code": "FORCADOS-001", "name": "Forcados Export Terminal — Ijaw Corridor", "lat_start": 5.35, "lon_start": 5.40, "lat_end": 5.28, "lon_end": 5.10, "length_km": 45, "baseline_pressure": 56.0, "baseline_flow": 240000},
    {"code": "ESCRAVOS-001", "name": "Escravos — Warri Crude Pipeline", "lat_start": 5.58, "lon_start": 5.20, "lat_end": 5.52, "lon_end": 5.75, "length_km": 60, "baseline_pressure": 42.0, "baseline_flow": 140000},
]


def generate_normal_reading(baseline_pressure: float, baseline_flow: float, timestamp: datetime) -> dict:
    """Generate a normal (non-anomalous) reading with small random noise."""
    return {
        "timestamp": timestamp.isoformat(),
        "pressure_bar": round(baseline_pressure + random.gauss(0, 1.5), 2),
        "flow_rate_bpd": round(baseline_flow + random.gauss(0, 5000), 0),
        "temperature_c": round(random.gauss(42, 3), 1),
        "vibration_hz": round(random.gauss(12, 2), 2),
        "is_simulated": True,
    }


def generate_anomaly_reading(baseline_pressure: float, baseline_flow: float, timestamp: datetime, anomaly_type: str) -> dict:
    """Generate anomalous reading matching a specific threat pattern."""
    base = generate_normal_reading(baseline_pressure, baseline_flow, timestamp)

    if anomaly_type == "theft":
        base["pressure_bar"] = round(baseline_pressure * random.uniform(0.75, 0.85), 2)
        base["flow_rate_bpd"] = round(baseline_flow * random.uniform(1.10, 1.25), 0)
        base["vibration_hz"] = round(random.uniform(25, 45), 2)

    elif anomaly_type == "leak":
        base["pressure_bar"] = round(baseline_pressure * random.uniform(0.70, 0.82), 2)
        base["flow_rate_bpd"] = round(baseline_flow * random.uniform(0.90, 1.02), 0)

    elif anomaly_type == "sabotage":
        base["pressure_bar"] = round(baseline_pressure * random.uniform(0.60, 0.75), 2)
        base["flow_rate_bpd"] = round(baseline_flow * random.uniform(0.60, 0.80), 0)
        base["vibration_hz"] = round(random.uniform(85, 120), 2)

    return base


def generate_historical_readings(segment_code: str, hours: int = 24) -> list[dict]:
    """Generate historical readings for a segment (mix of normal + occasional anomalies)."""
    segment = next((s for s in PIPELINE_SEGMENTS if s["code"] == segment_code), None)
    if not segment:
        return []

    readings = []
    now = datetime.utcnow()

    for i in range(hours * 12):  # every 5 minutes
        ts = now - timedelta(minutes=i * 5)
        # 5% chance of anomaly in any window
        if random.random() < 0.05:
            anomaly_type = random.choice(["theft", "leak", "sabotage"])
            reading = generate_anomaly_reading(
                segment["baseline_pressure"], segment["baseline_flow"], ts, anomaly_type
            )
            reading["injected_anomaly"] = anomaly_type
        else:
            reading = generate_normal_reading(
                segment["baseline_pressure"], segment["baseline_flow"], ts
            )
        readings.append(reading)

    return sorted(readings, key=lambda r: r["timestamp"])


def get_all_segments_with_risk() -> list[dict]:
    """Return all segments with synthetic risk scores for the map."""
    result = []
    risk_options = ["low", "medium", "high", "critical"]
    risk_weights = [0.45, 0.30, 0.18, 0.07]

    for seg in PIPELINE_SEGMENTS:
        risk = random.choices(risk_options, weights=risk_weights, k=1)[0]
        risk_score = {"low": random.uniform(0.0, 0.35), "medium": random.uniform(0.36, 0.60), "high": random.uniform(0.61, 0.84), "critical": random.uniform(0.85, 1.0)}[risk]
        result.append({
            **seg,
            "id": str(uuid.uuid4()),
            "risk_level": risk,
            "risk_score": round(risk_score, 3),
            "fluid_type": "crude_oil",
            "diameter_inches": random.choice([20, 24, 28, 32]),
            "install_year": random.randint(1975, 2010),
        })

    return result
