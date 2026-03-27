from sqlalchemy import Column, String, Float, Integer, DateTime, Enum, ForeignKey, Text, Boolean
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum


class Base(DeclarativeBase):
    pass


class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AnomalyType(str, enum.Enum):
    LEAK = "leak"
    THEFT = "theft"
    SABOTAGE = "sabotage"
    SENSOR_FAULT = "sensor_fault"
    PRESSURE_DROP = "pressure_drop"
    FLOW_MISMATCH = "flow_mismatch"
    NORMAL = "normal"


class AlertStatus(str, enum.Enum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    DISPATCHED = "dispatched"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class PipelineSegment(Base):
    __tablename__ = "pipeline_segments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    code = Column(String(20), unique=True, nullable=False)  # e.g. TNP-001
    start_point = Column(String(100))
    end_point = Column(String(100))
    lat_start = Column(Float)
    lon_start = Column(Float)
    lat_end = Column(Float)
    lon_end = Column(Float)
    length_km = Column(Float)
    diameter_inches = Column(Float)
    operating_pressure_bar = Column(Float)
    fluid_type = Column(String(50), default="crude_oil")
    install_year = Column(Integer)
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.LOW)
    risk_score = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    readings = relationship("SensorReading", back_populates="segment")
    alerts = relationship("Alert", back_populates="segment")


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    segment_id = Column(UUID(as_uuid=True), ForeignKey("pipeline_segments.id"))
    timestamp = Column(DateTime, nullable=False, index=True)
    pressure_bar = Column(Float)
    flow_rate_bpd = Column(Float)
    temperature_c = Column(Float)
    vibration_hz = Column(Float)
    is_anomalous = Column(Boolean, default=False)
    anomaly_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    segment = relationship("PipelineSegment", back_populates="readings")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    segment_id = Column(UUID(as_uuid=True), ForeignKey("pipeline_segments.id"))
    anomaly_type = Column(Enum(AnomalyType), nullable=False)
    risk_level = Column(Enum(RiskLevel), nullable=False)
    confidence = Column(Float)  # 0.0 - 1.0
    description = Column(Text)
    recommended_action = Column(Text)
    status = Column(Enum(AlertStatus), default=AlertStatus.OPEN)
    acknowledged_by = Column(String(100))
    acknowledged_at = Column(DateTime)
    resolved_at = Column(DateTime)
    evidence = Column(Text)  # JSON: pressure values, anomaly scores
    created_at = Column(DateTime, default=datetime.utcnow)

    segment = relationship("PipelineSegment", back_populates="alerts")
