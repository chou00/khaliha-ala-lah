# System Architecture Diagrams

## Network Topology

```mermaid
graph TB
    subgraph "SDN Controller"
        RYU[Ryu Controller<br/>OpenFlow 1.3]
    end
    
    subgraph "Network Layer"
        SWITCH[SDN Switch<br/>OpenFlow 1.3]
        H1[Host 1<br/>10.0.0.1]
        H2[Host 2<br/>10.0.0.2]
        H3[Host 3<br/>10.0.0.3]
        H4[Host 4<br/>10.0.0.4]
        FOG[Fog Node<br/>10.0.0.10]
    end
    
    subgraph "Fog Computing Layer"
        API[Fog AI API<br/>FastAPI<br/>:8000]
        MODEL[AI Model<br/>Isolation Forest]
    end
    
    subgraph "Visualization Layer"
        DASH[Dashboard<br/>Streamlit<br/>:8501]
    end
    
    RYU <-->|OpenFlow| SWITCH
    SWITCH <--> H1
    SWITCH <--> H2
    SWITCH <--> H3
    SWITCH <--> H4
    SWITCH <--> FOG
    FOG <--> API
    API <--> MODEL
    API <--> DASH
    RYU <-->|HTTP| API
```

## Data Flow

```mermaid
sequenceDiagram
    participant H as Host (Mininet)
    participant S as SDN Switch
    participant R as Ryu Controller
    participant F as Fog AI API
    participant M as AI Model
    participant D as Dashboard
    
    H->>S: Generate Traffic
    S->>R: Flow Statistics
    R->>F: POST /predict (features)
    F->>M: Predict Anomaly
    M->>F: Anomaly Result
    F->>R: Anomaly Detected
    R->>S: Block Flow (OpenFlow)
    S->>H: Traffic Blocked
    F->>D: Update Metrics
    D->>D: Display Real-time Data
```

## Component Architecture

```mermaid
graph LR
    subgraph "Mininet Topology"
        H1[Host 1]
        H2[Host 2]
        H3[Host 3]
        H4[Host 4]
        SW[SDN Switch]
    end
    
    subgraph "Control Plane"
        RC[Ryu Controller]
    end
    
    subgraph "Fog Layer"
        FA[Fog API]
        AD[Anomaly Detector]
        FE[Feature Extractor]
    end
    
    subgraph "Presentation"
        DS[Dashboard]
    end
    
    H1 --> SW
    H2 --> SW
    H3 --> SW
    H4 --> SW
    SW <--> RC
    SW --> FA
    RC --> FA
    FA --> AD
    FA --> FE
    FA --> DS
```

## API Architecture

```mermaid
graph TB
    subgraph "Fog AI API (FastAPI)"
        API[main.py]
        SCHEMA[schemas.py]
        MODEL[model.py]
        FEAT[features.py]
    end
    
    subgraph "Endpoints"
        PRED[/predict]
        TRAIN[/train]
        METRICS[/metrics]
        HEALTH[/health]
    end
    
    subgraph "External"
        RYU[Ryu Controller]
        DASH[Dashboard]
        MININET[Mininet]
    end
    
    API --> PRED
    API --> TRAIN
    API --> METRICS
    API --> HEALTH
    PRED --> MODEL
    TRAIN --> MODEL
    METRICS --> MODEL
    MODEL --> FEAT
    API --> SCHEMA
    RYU --> PRED
    DASH --> METRICS
    MININET --> RYU
```

## Anomaly Detection Flow

```mermaid
flowchart TD
    START[Traffic Captured] --> EXTRACT[Extract Features]
    EXTRACT --> VECTOR[21-D Feature Vector]
    VECTOR --> PREDICT[AI Model Prediction]
    PREDICT --> CHECK{Anomaly?}
    CHECK -->|Yes| SCORE{Score > 0.7?}
    CHECK -->|No| NORMAL[Log Normal]
    SCORE -->|Yes| BLOCK[SDN Block Flow]
    SCORE -->|No| LOG[Log Anomaly]
    BLOCK --> DASH[Update Dashboard]
    LOG --> DASH
    NORMAL --> DASH
```

