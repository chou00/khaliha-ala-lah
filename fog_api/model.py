"""
AI Model module for Fog API
"""

import numpy as np
import pickle
import os
import logging
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from datetime import datetime
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


class FogAnomalyModel:
    """Anomaly detection model for Fog AI API"""
    
    def __init__(self, model_type: str = "isolation_forest"):
        """
        Initialize anomaly detection model
        
        Args:
            model_type: Type of model ('isolation_forest' or 'autoencoder')
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.model_path = f'models/{model_type}_model.pkl'
        self.scaler_path = f'models/{model_type}_scaler.pkl'
        
        # Create models directory
        os.makedirs('models', exist_ok=True)
        
        # Statistics
        self.total_predictions = 0
        self.anomalies_detected = 0
        self.prediction_times = []
        
        logger.info(f"Initialized {model_type} model")
    
    def train(self, training_data: np.ndarray, contamination: float = 0.1) -> bool:
        """
        Train the anomaly detection model
        
        Args:
            training_data: Training data (numpy array)
            contamination: Expected proportion of anomalies
            
        Returns:
            True if training successful
        """
        try:
            logger.info(f"Training {self.model_type} model on {len(training_data)} samples")
            
            # Scale features
            X_scaled = self.scaler.fit_transform(training_data)
            
            # Train model based on type
            if self.model_type == 'isolation_forest':
                self.model = IsolationForest(
                    contamination=contamination,
                    random_state=42,
                    n_estimators=100
                )
                self.model.fit(X_scaled)
                
            elif self.model_type == 'autoencoder':
                success = self._train_autoencoder(X_scaled)
                if not success:
                    logger.warning("Autoencoder training failed, falling back to Isolation Forest")
                    self.model_type = 'isolation_forest'
                    self.model = IsolationForest(contamination=contamination, random_state=42)
                    self.model.fit(X_scaled)
            else:
                logger.error(f"Unknown model type: {self.model_type}")
                return False
            
            self.is_trained = True
            self._save_model()
            logger.info("Model training completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error training model: {e}", exc_info=True)
            return False
    
    def predict(self, features: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict anomalies
        
        Args:
            features: Feature vectors (numpy array, shape: (n_samples, n_features))
            
        Returns:
            Tuple of (predictions, scores)
            - predictions: -1 for anomaly, 1 for normal
            - scores: Anomaly scores (0-1, higher = more anomalous)
        """
        if not self.is_trained:
            logger.error("Model not trained yet")
            return np.ones(len(features)), np.zeros(len(features))
        
        try:
            start_time = datetime.now()
            
            # Scale features
            X_scaled = self.scaler.transform(features)
            
            # Predict
            if self.model_type == 'isolation_forest':
                predictions = self.model.predict(X_scaled)
                scores = -self.model.score_samples(X_scaled)
            elif self.model_type == 'autoencoder':
                predictions, scores = self._predict_autoencoder(X_scaled)
            else:
                predictions = np.ones(len(features))
                scores = np.zeros(len(features))
            
            # Normalize scores to [0, 1]
            if len(scores) > 0:
                scores = (scores - scores.min()) / (scores.max() - scores.min() + 1e-8)
            
            # Update statistics
            elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
            self.prediction_times.append(elapsed_ms)
            self.total_predictions += len(features)
            self.anomalies_detected += np.sum(predictions == -1)
            
            # Keep only last 1000 prediction times
            if len(self.prediction_times) > 1000:
                self.prediction_times = self.prediction_times[-1000:]
            
            return predictions, scores
            
        except Exception as e:
            logger.error(f"Error in prediction: {e}", exc_info=True)
            return np.ones(len(features)), np.zeros(len(features))
    
    def _train_autoencoder(self, X_scaled: np.ndarray) -> bool:
        """Train autoencoder model"""
        try:
            import tensorflow as tf
            from tensorflow import keras
            from tensorflow.keras import layers
            
            input_dim = X_scaled.shape[1]
            
            # Build autoencoder
            input_layer = keras.Input(shape=(input_dim,))
            encoded = layers.Dense(64, activation='relu')(input_layer)
            encoded = layers.Dense(32, activation='relu')(encoded)
            decoded = layers.Dense(64, activation='relu')(encoded)
            decoded = layers.Dense(input_dim, activation='linear')(decoded)
            
            autoencoder = keras.Model(input_layer, decoded)
            autoencoder.compile(optimizer='adam', loss='mse')
            
            # Train
            autoencoder.fit(
                X_scaled, X_scaled,
                epochs=50,
                batch_size=32,
                validation_split=0.2,
                verbose=0
            )
            
            self.model = autoencoder
            logger.info("Autoencoder trained successfully")
            return True
            
        except ImportError:
            logger.warning("TensorFlow not available")
            return False
        except Exception as e:
            logger.error(f"Error training autoencoder: {e}")
            return False
    
    def _predict_autoencoder(self, X_scaled: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Predict using autoencoder"""
        if self.model is None:
            return np.ones(len(X_scaled)), np.zeros(len(X_scaled))
        
        try:
            reconstructed = self.model.predict(X_scaled, verbose=0)
            mse = np.mean((X_scaled - reconstructed) ** 2, axis=1)
            threshold = np.percentile(mse, 90)  # 90th percentile as threshold
            predictions = np.where(mse > threshold, -1, 1)
            return predictions, mse
        except Exception as e:
            logger.error(f"Error in autoencoder prediction: {e}")
            return np.ones(len(X_scaled)), np.zeros(len(X_scaled))
    
    def _save_model(self):
        """Save trained model"""
        try:
            if self.model_type == 'isolation_forest':
                with open(self.model_path, 'wb') as f:
                    pickle.dump(self.model, f)
                with open(self.scaler_path, 'wb') as f:
                    pickle.dump(self.scaler, f)
            elif self.model_type == 'autoencoder' and self.model is not None:
                try:
                    self.model.save(f'models/{self.model_type}_model.h5')
                    with open(self.scaler_path, 'wb') as f:
                        pickle.dump(self.scaler, f)
                except Exception as e:
                    logger.error(f"Error saving autoencoder: {e}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    def load_model(self) -> bool:
        """Load trained model"""
        try:
            if self.model_type == 'isolation_forest':
                if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
                    with open(self.model_path, 'rb') as f:
                        self.model = pickle.load(f)
                    with open(self.scaler_path, 'rb') as f:
                        self.scaler = pickle.load(f)
                    self.is_trained = True
                    logger.info("Model loaded successfully")
                    return True
            elif self.model_type == 'autoencoder':
                try:
                    import tensorflow as tf
                    model_path = f'models/{self.model_type}_model.h5'
                    if os.path.exists(model_path) and os.path.exists(self.scaler_path):
                        self.model = tf.keras.models.load_model(model_path)
                        with open(self.scaler_path, 'rb') as f:
                            self.scaler = pickle.load(f)
                        self.is_trained = True
                        logger.info("Model loaded successfully")
                        return True
                except Exception as e:
                    logger.warning(f"Could not load autoencoder: {e}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
        
        return False
    
    def generate_training_data(self, n_samples: int = 1000, n_features: int = 21) -> np.ndarray:
        """
        Generate synthetic training data
        
        Args:
            n_samples: Number of training samples
            n_features: Number of features
            
        Returns:
            numpy array of training data
        """
        logger.info(f"Generating {n_samples} synthetic training samples")
        
        np.random.seed(42)
        
        # Generate normal traffic patterns
        data = np.random.normal(0, 1, (n_samples, n_features))
        
        # Add realistic patterns
        data[:, 0] = np.abs(data[:, 0]) * 100  # packet_count
        data[:, 1] = np.abs(data[:, 1]) * 10   # packet_rate
        data[:, 2] = np.abs(data[:, 2]) * 10000  # total_bytes
        
        return data
    
    def get_metrics(self) -> dict:
        """Get model performance metrics"""
        avg_latency = np.mean(self.prediction_times) if self.prediction_times else 0.0
        false_positive_rate = 0.0  # Would need ground truth to calculate
        
        return {
            'total_predictions': self.total_predictions,
            'anomalies_detected': self.anomalies_detected,
            'false_positive_rate': false_positive_rate,
            'detection_latency_ms': avg_latency,
            'model_type': self.model_type,
            'is_trained': self.is_trained
        }

