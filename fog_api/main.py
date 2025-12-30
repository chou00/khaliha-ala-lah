"""
Fog AI API - FastAPI REST API for Anomaly Detection
"""

import os
import time
import psutil
import logging
from datetime import datetime
from typing import List
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from fog_api.model import FogAnomalyModel
from fog_api.features import FeatureExtractor
from fog_api.schemas import (
    PredictionRequest, PredictionResponse,
    TrainingRequest, TrainingResponse,
    MetricsResponse, HealthResponse
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global state
model: FogAnomalyModel = None
feature_extractor: FeatureExtractor = None
start_time: float = time.time()
blocked_flows: int = 0

# Create necessary directories
os.makedirs('models', exist_ok=True)
os.makedirs('logs', exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown"""
    global model, feature_extractor
    
    # Startup
    logger.info("Starting Fog AI API...")
    
    # Initialize model
    model_type = os.getenv('MODEL_TYPE', 'isolation_forest')
    model = FogAnomalyModel(model_type=model_type)
    
    # Try to load existing model
    if not model.load_model():
        logger.info("No pre-trained model found, generating training data...")
        training_data = model.generate_training_data(n_samples=1000, n_features=21)
        model.train(training_data, contamination=0.1)
    
    # Initialize feature extractor
    feature_extractor = FeatureExtractor(window_size=60)
    
    logger.info("Fog AI API started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Fog AI API...")


# Create FastAPI app
app = FastAPI(
    title="Fog AI Anomaly Detection API",
    description="REST API for real-time network anomaly detection using Fog Computing",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/predict", response_model=PredictionResponse)
async def predict_anomaly(request: PredictionRequest):
    """
    Predict if network traffic features represent an anomaly
    
    Args:
        request: Prediction request with feature vector
        
    Returns:
        Prediction response with anomaly detection result
    """
    global model
    
    if model is None or not model.is_trained:
        raise HTTPException(status_code=503, detail="Model not trained yet")
    
    try:
        # Validate feature vector
        if len(request.features) != 21:
            raise HTTPException(
                status_code=400,
                detail=f"Expected 21 features, got {len(request.features)}"
            )
        
        # Convert to numpy array
        features = np.array(request.features).reshape(1, -1)
        
        # Predict
        predictions, scores = model.predict(features)
        
        is_anomaly = predictions[0] == -1
        anomaly_score = float(scores[0])
        
        # Update blocked flows if anomaly detected
        global blocked_flows
        if is_anomaly and anomaly_score > 0.7:
            blocked_flows += 1
        
        return PredictionResponse(
            is_anomaly=is_anomaly,
            anomaly_score=anomaly_score,
            prediction=int(predictions[0]),
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error in prediction: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/train", response_model=TrainingResponse)
async def train_model(request: TrainingRequest):
    """
    Train the anomaly detection model
    
    Args:
        request: Training request with training data
        
    Returns:
        Training response with training status
    """
    global model
    
    try:
        # Validate training data
        if not request.training_data:
            raise HTTPException(status_code=400, detail="Training data is empty")
        
        # Convert to numpy array
        training_data = np.array(request.training_data)
        
        # Validate dimensions
        if len(training_data.shape) != 2:
            raise HTTPException(status_code=400, detail="Training data must be 2D array")
        
        if training_data.shape[1] != 21:
            raise HTTPException(
                status_code=400,
                detail=f"Expected 21 features per sample, got {training_data.shape[1]}"
            )
        
        # Create new model if type changed
        if model is None or model.model_type != request.model_type:
            model = FogAnomalyModel(model_type=request.model_type)
        
        # Train model
        success = model.train(training_data, contamination=request.contamination)
        
        if success:
            return TrainingResponse(
                success=True,
                message="Model trained successfully",
                samples_trained=len(training_data),
                model_type=request.model_type
            )
        else:
            raise HTTPException(status_code=500, detail="Model training failed")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in training: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Training error: {str(e)}")


@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """
    Get system and model performance metrics
    
    Returns:
        Metrics response with performance data
    """
    global model, blocked_flows, start_time
    
    if model is None:
        raise HTTPException(status_code=503, detail="Model not initialized")
    
    try:
        # Get model metrics
        model_metrics = model.get_metrics()
        
        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        
        # Calculate packets per second (approximate)
        total_predictions = model_metrics['total_predictions']
        uptime = time.time() - start_time
        packets_per_second = total_predictions / uptime if uptime > 0 else 0.0
        
        return MetricsResponse(
            total_predictions=model_metrics['total_predictions'],
            anomalies_detected=model_metrics['anomalies_detected'],
            false_positive_rate=model_metrics['false_positive_rate'],
            detection_latency_ms=model_metrics['detection_latency_ms'],
            packets_per_second=packets_per_second,
            cpu_usage_percent=cpu_percent,
            memory_usage_percent=memory_percent,
            model_accuracy=None,  # Would need ground truth
            blocked_flows=blocked_flows,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error getting metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Metrics error: {str(e)}")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    
    Returns:
        Health response with service status
    """
    global model, start_time
    
    uptime = time.time() - start_time
    
    return HealthResponse(
        status="healthy" if model is not None and model.is_trained else "initializing",
        model_loaded=model is not None and model.is_trained,
        model_type=model.model_type if model is not None else None,
        uptime_seconds=uptime,
        version="1.0.0"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

