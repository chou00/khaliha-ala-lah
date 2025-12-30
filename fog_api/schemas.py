"""
Pydantic schemas for Fog AI API
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class FeatureVector(BaseModel):
    """Feature vector for anomaly detection"""
    features: List[float] = Field(..., description="21-dimensional feature vector")
    timestamp: Optional[str] = Field(None, description="Timestamp of the features")


class PredictionRequest(BaseModel):
    """Request for anomaly prediction"""
    features: List[float] = Field(..., description="21-dimensional feature vector")
    timestamp: Optional[str] = Field(None, description="Timestamp of the features")


class PredictionResponse(BaseModel):
    """Response from prediction endpoint"""
    is_anomaly: bool = Field(..., description="True if anomaly detected")
    anomaly_score: float = Field(..., ge=0.0, le=1.0, description="Anomaly score (0-1)")
    prediction: int = Field(..., description="Prediction: -1 for anomaly, 1 for normal")
    timestamp: str = Field(..., description="Timestamp of prediction")


class TrainingRequest(BaseModel):
    """Request for model training"""
    training_data: List[List[float]] = Field(..., description="Training data matrix")
    model_type: str = Field(default="isolation_forest", description="Model type")
    contamination: Optional[float] = Field(0.1, ge=0.0, le=0.5, description="Expected anomaly proportion")


class TrainingResponse(BaseModel):
    """Response from training endpoint"""
    success: bool = Field(..., description="Training success status")
    message: str = Field(..., description="Training message")
    samples_trained: int = Field(..., description="Number of training samples")
    model_type: str = Field(..., description="Model type used")


class MetricsResponse(BaseModel):
    """Response from metrics endpoint"""
    total_predictions: int = Field(..., description="Total number of predictions")
    anomalies_detected: int = Field(..., description="Number of anomalies detected")
    false_positive_rate: float = Field(..., ge=0.0, le=1.0, description="False positive rate")
    detection_latency_ms: float = Field(..., ge=0.0, description="Average detection latency in ms")
    packets_per_second: float = Field(..., ge=0.0, description="Packets processed per second")
    cpu_usage_percent: float = Field(..., ge=0.0, le=100.0, description="CPU usage percentage")
    memory_usage_percent: float = Field(..., ge=0.0, le=100.0, description="Memory usage percentage")
    model_accuracy: Optional[float] = Field(None, ge=0.0, le=1.0, description="Model accuracy if available")
    blocked_flows: int = Field(..., ge=0, description="Number of blocked flows")
    timestamp: str = Field(..., description="Timestamp of metrics")


class HealthResponse(BaseModel):
    """Response from health check endpoint"""
    status: str = Field(..., description="Service status")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    model_type: Optional[str] = Field(None, description="Model type")
    uptime_seconds: float = Field(..., ge=0.0, description="Service uptime in seconds")
    version: str = Field(default="1.0.0", description="API version")

