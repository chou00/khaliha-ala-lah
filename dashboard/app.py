"""
Real-time Dashboard for Fog AI Anomaly Detection System
Built with Streamlit
"""

import streamlit as st
import requests
import time
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
import sys

# Configuration
API_BASE_URL = os.getenv('FOG_API_URL', 'http://localhost:8000')
REFRESH_INTERVAL = 2  # seconds

# Page configuration
st.set_page_config(
    page_title="Fog AI Anomaly Detection Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .anomaly-alert {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #f44336;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=1)
def fetch_metrics():
    """Fetch metrics from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/metrics", timeout=2)
        if response.status_code == 200:
            return response.json()
        return None
    except requests.exceptions.ConnectionError:
        return None
    except requests.exceptions.Timeout:
        return None
    except Exception as e:
        return None


@st.cache_data(ttl=1)
def fetch_health():
    """Fetch health status from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        if response.status_code == 200:
            return response.json()
        return None
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        return None
    except Exception:
        return None


def main():
    """Main dashboard function"""
    
    # Header
    st.markdown('<div class="main-header">🔍 Fog AI Network Anomaly Detection Dashboard</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        api_url = st.text_input("API URL", value=API_BASE_URL)
        refresh_interval = st.slider("Refresh Interval (seconds)", 1, 10, REFRESH_INTERVAL)
        auto_refresh = st.checkbox("Auto Refresh", value=True)
        
        st.header("📊 System Status")
        health = fetch_health()
        if health:
            status_color = "🟢" if health['status'] == 'healthy' else "🟡"
            st.write(f"{status_color} Status: {health['status'].upper()}")
            st.write(f"Model: {health.get('model_type', 'N/A')}")
            st.write(f"Uptime: {int(health['uptime_seconds'])}s")
        else:
            st.error("❌ API not reachable")
    
    # Main content
    if auto_refresh:
        time.sleep(refresh_interval)
        st.rerun()
    
    # Fetch metrics
    metrics = fetch_metrics()
    
    if metrics is None:
        st.error("⚠️ Unable to fetch metrics from API. Make sure the Fog AI API is running.")
        st.info(f"Expected API URL: {API_BASE_URL}")
        return
    
    # Key Metrics Row
    st.header("📈 Real-time Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🚨 Anomalies Detected",
            value=metrics['anomalies_detected'],
            delta=f"{metrics['total_predictions']} total"
        )
    
    with col2:
        st.metric(
            label="📦 Packets/sec",
            value=f"{metrics['packets_per_second']:.2f}",
            delta=f"{metrics['total_predictions']} total"
        )
    
    with col3:
        st.metric(
            label="⚡ Detection Latency",
            value=f"{metrics['detection_latency_ms']:.2f} ms",
            delta="Average"
        )
    
    with col4:
        st.metric(
            label="🛡️ Blocked Flows",
            value=metrics['blocked_flows'],
            delta="SDN Actions"
        )
    
    # System Resources Row
    st.header("💻 System Resources")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        cpu_usage = metrics['cpu_usage_percent']
        st.metric("🖥️ CPU Usage", f"{cpu_usage:.1f}%")
        st.progress(cpu_usage / 100)
    
    with col2:
        mem_usage = metrics['memory_usage_percent']
        st.metric("💾 Memory Usage", f"{mem_usage:.1f}%")
        st.progress(mem_usage / 100)
    
    with col3:
        false_pos_rate = metrics['false_positive_rate']
        st.metric("📊 False Positive Rate", f"{false_pos_rate*100:.2f}%")
        st.progress(false_pos_rate)
    
    # Charts Row
    st.header("📊 Performance Charts")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Anomaly Detection Chart
        st.subheader("Anomaly Detection Over Time")
        
        # Create sample time series data (in real implementation, fetch from logs)
        time_points = pd.date_range(end=datetime.now(), periods=20, freq='1min')
        anomaly_data = {
            'timestamp': time_points,
            'anomalies': [metrics['anomalies_detected']] * 20,
            'normal': [metrics['total_predictions'] - metrics['anomalies_detected']] * 20
        }
        df_anomalies = pd.DataFrame(anomaly_data)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_anomalies['timestamp'],
            y=df_anomalies['anomalies'],
            name='Anomalies',
            line=dict(color='red', width=2)
        ))
        fig.add_trace(go.Scatter(
            x=df_anomalies['timestamp'],
            y=df_anomalies['normal'],
            name='Normal',
            line=dict(color='green', width=2)
        ))
        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Count",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Traffic Rate Chart
        st.subheader("Traffic Rate")
        
        time_points = pd.date_range(end=datetime.now(), periods=20, freq='1min')
        traffic_data = {
            'timestamp': time_points,
            'packets_per_second': [metrics['packets_per_second']] * 20
        }
        df_traffic = pd.DataFrame(traffic_data)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_traffic['timestamp'],
            y=df_traffic['packets_per_second'],
            name='Packets/sec',
            fill='tozeroy',
            line=dict(color='blue', width=2)
        ))
        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Packets/sec",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # SDN Mitigation Actions
    st.header("🛡️ SDN Mitigation Actions")
    
    if metrics['blocked_flows'] > 0:
        st.warning(f"⚠️ {metrics['blocked_flows']} flows have been blocked by SDN controller")
        
        # Create table of blocked flows (sample data)
        blocked_flows_data = {
            'Flow ID': [f"flow_{i}" for i in range(1, min(metrics['blocked_flows'] + 1, 11))],
            'Source IP': ['10.0.0.1'] * min(metrics['blocked_flows'], 10),
            'Destination IP': ['10.0.0.2'] * min(metrics['blocked_flows'], 10),
            'Action': ['BLOCKED'] * min(metrics['blocked_flows'], 10),
            'Timestamp': [datetime.now().isoformat()] * min(metrics['blocked_flows'], 10)
        }
        df_blocked = pd.DataFrame(blocked_flows_data)
        st.dataframe(df_blocked, use_container_width=True)
    else:
        st.info("✅ No flows blocked. Network traffic is normal.")
    
    # Model Accuracy Metrics
    st.header("🎯 Model Performance")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Total Predictions",
            metrics['total_predictions']
        )
    
    with col2:
        anomaly_rate = (metrics['anomalies_detected'] / max(metrics['total_predictions'], 1)) * 100
        st.metric(
            "Anomaly Rate",
            f"{anomaly_rate:.2f}%"
        )
    
    with col3:
        st.metric(
            "Detection Latency",
            f"{metrics['detection_latency_ms']:.2f} ms"
        )
    
    # Footer
    st.markdown("---")
    st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.markdown(f"**API Endpoint:** {API_BASE_URL}")


if __name__ == "__main__":
    main()

