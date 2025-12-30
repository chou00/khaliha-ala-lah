# Fog-based AI Network Anomaly Detection System

**Production-quality simulation of a Fog Computing-based AI Network Anomaly Detection System using Mininet, SDN (Ryu Controller), and FastAPI**

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Features](#features)
4. [Prerequisites](#prerequisites)
5. [Installation](#installation)
6. [Usage](#usage)
7. [Project Structure](#project-structure)
8. [API Documentation](#api-documentation)
9. [Dashboard](#dashboard)
10. [Performance Metrics](#performance-metrics)
11. [Troubleshooting](#troubleshooting)
12. [Contributing](#contributing)

---

## 🎯 Project Overview

This project implements a **fully simulated Fog-based AI Network Anomaly Detection System** that:

- Simulates realistic network topologies using **Mininet**
- Uses **SDN (Software-Defined Networking)** with **Ryu Controller** (OpenFlow 1.3) for dynamic traffic management
- Deploys **Fog Node** with **AI-powered anomaly detection** via REST API
- Detects network anomalies in **real-time** with low latency
- Automatically mitigates threats via **dynamic SDN rules**
- Provides **real-time dashboard** for monitoring

### Key Benefits

- **Low Latency**: Analysis at the edge (Fog level) reduces detection time
- **Scalable**: Modular architecture allows adding more Fog nodes
- **Intelligent**: AI models (Isolation Forest, Autoencoder)
- **Automatic Mitigation**: SDN controller blocks suspicious traffic automatically
- **Real-time Monitoring**: Live dashboard with metrics and visualizations

---

## 🏗️ System Architecture

### Network Topology

```
┌─────────────────────────────────────────────────────────────┐
│                    SDN Controller (Ryu)                      │
│              - OpenFlow 1.3                                   │
│              - Flow Statistics Collection                    │
│              - Dynamic Rule Application                      │
│              - Communication with Fog API                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                ┌──────▼──────┐
                │  SDN Switch │
                │   (OpenFlow) │
                └──┬───┬───┬───┘
                   │   │   │
        ┌──────────┼───┼───┼──────────┐
        │          │   │   │          │
     ┌──▼──┐   ┌──▼──▼──▼──┐   ┌───▼──┐
     │  H1 │   │  H2  H3 H4 │   │ Fog1 │
     │Host │   │  Hosts     │   │ Node │
     └─────┘   └────────────┘   └───┬──┘
                                    │
                           ┌────────▼────────┐
                           │   Fog AI API     │
                           │   (FastAPI)      │
                           │  - /predict      │
                           │  - /train        │
                           │  - /metrics      │
                           │  - /health       │
                           └────────┬────────┘
                                    │
                           ┌────────▼────────┐
                           │   Dashboard     │
                           │   (Streamlit)   │
                           │  - Real-time    │
                           │  - Metrics      │
                           │  - Visualizations│
                           └─────────────────┘
```

### Data Flow

```
1. Traffic Generation (Mininet Hosts)
   │
   ▼
2. SDN Switch (OpenFlow 1.3)
   │
   ▼
3. Ryu Controller
   │
   ├─► Flow Statistics Collection
   │
   └─► Feature Extraction
       │
       ▼
4. Fog AI API (/predict)
   │
   ├─► Isolation Forest Model
   │
   └─► Anomaly Detection
       │
       ├─► Normal Traffic ──► Continue
       │
       └─► Anomaly Detected ──► SDN Mitigation
           │
           ▼
5. SDN Controller Blocks Flow
   │
   ▼
6. Dashboard Updates (Real-time)
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Mininet Topology                        │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐                     │
│  │  H1  │  │  H2  │  │  H3  │  │  H4  │                     │
│  └───┬──┘  └───┬──┘  └───┬──┘  └───┬──┘                     │
│      └─────────┴─────────┴─────────┘                       │
│                    │                                         │
│              ┌─────▼─────┐                                   │
│              │ SDN Switch │                                   │
│              └─────┬─────┘                                   │
│                    │                                         │
│              ┌─────▼─────┐                                   │
│              │  Fog Node  │                                   │
│              └─────┬─────┘                                   │
└────────────────────┼───────────────────────────────────────┘
                      │
         ┌────────────┼────────────┐
         │            │            │
    ┌────▼────┐  ┌───▼────┐  ┌───▼────┐
    │  Ryu    │  │  Fog   │  │Streamlit│
    │Controller│  │  API   │  │Dashboard│
    └─────────┘  └────────┘  └────────┘
```

---

## ✨ Features

### Core Features

- ✅ **Mininet Network Simulation**: Realistic network topology with multiple hosts and SDN switch
- ✅ **SDN Control**: Ryu controller for dynamic flow management (OpenFlow 1.3)
- ✅ **Fog Computing**: Distributed analysis at network edge
- ✅ **AI Anomaly Detection**: ML models (Isolation Forest, Autoencoder)
- ✅ **REST API**: FastAPI-based microservice architecture
- ✅ **Real-time Analysis**: Low-latency detection and response
- ✅ **Automatic Mitigation**: SDN rules block suspicious traffic
- ✅ **Live Dashboard**: Real-time monitoring with Streamlit
- ✅ **Comprehensive Logging**: JSON-formatted logs for analysis

### Anomaly Detection Capabilities

- **Port Scanning**: Detects network reconnaissance attacks
- **TCP/UDP Floods**: Identifies DDoS attempts
- **Burst Traffic**: Detects sudden traffic spikes
- **Protocol Anomalies**: Identifies unusual protocol distributions
- **Flow Anomalies**: Detects abnormal connection patterns

---

## 📦 Prerequisites

### System Requirements

- **Host OS**: Windows 10
- **Virtualization**: VMware Workstation
- **Guest OS**: Kali Linux 2024.x
- **Python**: 3.10.x only
- **RAM**: Minimum 4GB (8GB recommended)
- **CPU**: Multi-core recommended

### Software Dependencies

#### System Packages (Kali Linux)

```bash
sudo apt-get update
sudo apt-get install -y \
    python3-pip \
    python3-dev \
    python3-venv \
    build-essential \
    tshark \
    wireshark-common \
    iperf3 \
    hping3 \
    nmap \
    net-tools \
    mininet
```

#### Python Dependencies

All Python dependencies are listed in `requirements.txt` with **pinned versions** for compatibility.

---

## 🚀 Installation

### Step 1: Clone or Download Project

```bash
cd fog-ai-anomaly-detection
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Kali Linux
```

### Step 3: Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Verify Installation

```bash
# Check Mininet
sudo mn --version

# Check Ryu
python3 -c "import ryu; print('Ryu OK')"

# Check Python packages
python3 -c "import fastapi, streamlit, sklearn; print('Dependencies OK')"
```

### Step 5: Set Permissions

```bash
chmod +x run.sh
```

---

## 💻 Usage

### Quick Start (Automated)

```bash
# Start all components
./run.sh
```

This script will:
1. Start Ryu SDN Controller
2. Start Fog AI API (FastAPI)
3. Start Dashboard (Streamlit)
4. Start Mininet Topology

### Manual Execution

#### Terminal 1: Ryu Controller

```bash
cd ryu_controller
ryu-manager controller.py --verbose
```

#### Terminal 2: Fog AI API

```bash
cd fog_api
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000
```

#### Terminal 3: Dashboard

```bash
cd dashboard
streamlit run app.py --server.port 8501
```

#### Terminal 4: Mininet Topology

```bash
cd mininet
sudo python3 topology.py
```

### Access Points

- **Fog AI API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8501
- **Ryu Controller**: http://localhost:6633

### Generate Anomalous Traffic

In the Mininet CLI:

```bash
# Port scan
h1 nmap -sS -p 1-1000 10.0.0.2-4

# TCP flood
h1 hping3 -S -p 80 --flood 10.0.0.2

# UDP flood
h1 hping3 --udp -p 53 --flood 10.0.0.3

# Burst traffic
h1 for i in {1..100}; do iperf3 -c 10.0.0.2 -t 0.1 -b 100M; done
```

---

## 📁 Project Structure

```
fog-ai-anomaly-detection/
│
├── mininet/
│   └── topology.py              # Mininet network topology
│
├── ryu_controller/
│   └── controller.py             # Ryu SDN controller (OpenFlow 1.3)
│
├── fog_api/
│   ├── __init__.py
│   ├── main.py                   # FastAPI application
│   ├── model.py                  # AI model implementation
│   ├── features.py               # Feature extraction
│   └── schemas.py                # Pydantic schemas
│
├── dashboard/
│   └── app.py                    # Streamlit dashboard
│
├── logs/                         # Log files
│   ├── controller.log
│   ├── fog_api.log
│   └── dashboard.log
│
├── models/                       # Trained AI models
│
├── diagrams/                     # Architecture diagrams
│
├── requirements.txt              # Python dependencies (pinned versions)
├── .env.example                  # Environment variables template
├── run.sh                        # Execution script
└── README.md                     # This file
```

---

## 🔌 API Documentation

### Endpoints

#### POST `/predict`

Predict if network traffic features represent an anomaly.

**Request:**
```json
{
  "features": [100.0, 10.5, 10000.0, ...],  // 21 features
  "timestamp": "2024-01-01T12:00:00"
}
```

**Response:**
```json
{
  "is_anomaly": true,
  "anomaly_score": 0.85,
  "prediction": -1,
  "timestamp": "2024-01-01T12:00:00"
}
```

#### POST `/train`

Train the anomaly detection model.

**Request:**
```json
{
  "training_data": [[...], [...], ...],  // 2D array
  "model_type": "isolation_forest",
  "contamination": 0.1
}
```

#### GET `/metrics`

Get system and model performance metrics.

**Response:**
```json
{
  "total_predictions": 1000,
  "anomalies_detected": 50,
  "false_positive_rate": 0.05,
  "detection_latency_ms": 2.5,
  "packets_per_second": 100.0,
  "cpu_usage_percent": 25.5,
  "memory_usage_percent": 45.2,
  "blocked_flows": 10,
  "timestamp": "2024-01-01T12:00:00"
}
```

#### GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_type": "isolation_forest",
  "uptime_seconds": 3600.0,
  "version": "1.0.0"
}
```

### Interactive API Documentation

Visit http://localhost:8000/docs for Swagger UI documentation.

---

## 📊 Dashboard

The Streamlit dashboard provides:

- **Real-time Metrics**: Live traffic rate, anomalies detected, CPU/memory usage
- **Performance Charts**: Anomaly detection over time, traffic rate visualization
- **SDN Mitigation Actions**: List of blocked flows
- **Model Performance**: Accuracy metrics, detection latency
- **System Resources**: CPU and memory usage monitoring

Access at: http://localhost:8501

---

## 📈 Performance Metrics

### Metrics Collected

- **Detection Latency**: Time from anomaly to detection (ms)
- **False Positive Rate**: Percentage of false alarms
- **CPU Usage**: Resource consumption at Fog node
- **Memory Usage**: RAM consumption
- **Throughput**: Packets analyzed per second
- **Blocked Flows**: Number of flows blocked by SDN controller

### Expected Performance

- Detection Latency: < 5ms
- False Positive Rate: < 10%
- CPU Usage: < 50% (normal operation)
- Memory Usage: < 500MB
- Throughput: 100-1000 packets/sec

---

## 🐛 Troubleshooting

### Issue: Mininet requires sudo

**Solution**: Run Mininet commands with `sudo`

```bash
sudo python3 topology.py
```

### Issue: Fog API not reachable

**Solution**: Check if API is running and port 8000 is available

```bash
# Check if API is running
ps aux | grep uvicorn

# Check port
netstat -tuln | grep 8000
```

### Issue: Dashboard not loading

**Solution**: Check Streamlit is running and API URL is correct

```bash
# Check Streamlit
ps aux | grep streamlit

# Verify API URL in dashboard/app.py
```

### Issue: Import errors

**Solution**: Ensure virtual environment is activated and dependencies installed

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Model training fails

**Solution**: Use Isolation Forest (doesn't require TensorFlow)

```bash
# Model type is set in .env or environment variable
export MODEL_TYPE=isolation_forest
```

---

## 🎓 Academic & Professional Value

This project demonstrates:

- **Fog Computing** architecture
- **SDN** implementation with OpenFlow 1.3
- **AI/ML** for network security
- **REST API** microservice design
- **Real-time** system design
- **Production-quality** code

**Ideal for**:
- Network Security courses
- Cloud Computing projects
- AI/ML applications
- SDN research
- SOC (Security Operations Center) training

---

## 📝 License

This project is provided as-is for educational and research purposes.

---

## 👥 Contributing

Contributions welcome! Areas for improvement:

- Additional anomaly detection models
- Better visualization
- Docker containerization
- Integration with SIEM systems
- Performance optimizations
- Real-time log streaming

---

## 📧 Support

For issues or questions:

1. Check the Troubleshooting section
2. Review logs in `logs/` directory
3. Verify all prerequisites are met
4. Check API documentation at http://localhost:8000/docs

---

## 🎯 Future Enhancements

- [ ] Docker containerization
- [ ] Real-time log streaming to dashboard
- [ ] SIEM integration
- [ ] Multi-Fog coordination
- [ ] Advanced visualization
- [ ] Export to CSV/Excel
- [ ] Performance benchmarking tools
- [ ] Autoencoder model support (requires TensorFlow)

---

**Last Updated**: December 2024  
**Version**: 1.0.0  
**Status**: Production-ready  
**Python Version**: 3.10.x  
**Compatibility**: Windows 10 (host) + Kali Linux 2024.x (VM)
