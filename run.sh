#!/bin/bash

# Fog-based AI Network Anomaly Detection System
# Execution Script
#
# This script starts all components of the system:
# 1. Ryu SDN Controller
# 2. Fog AI API (FastAPI)
# 3. Dashboard (Streamlit)
# 4. Mininet Topology

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

# Create necessary directories
mkdir -p logs models datasets diagrams

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Fog-based AI Network Anomaly Detection${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 not found${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
if [[ $(echo "$PYTHON_VERSION < 3.10" | bc -l 2>/dev/null || echo "1") == "1" ]]; then
    echo -e "${RED}Error: Python 3.10+ required, found $PYTHON_VERSION${NC}"
    exit 1
fi

# Check virtual environment
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.deps_installed" ]; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    pip install --upgrade pip
    pip install -r requirements.txt
    touch venv/.deps_installed
fi

# Check Mininet
if ! command -v mn &> /dev/null; then
    echo -e "${YELLOW}Warning: Mininet not found. Install with: sudo apt-get install mininet${NC}"
fi

# Check Ryu
if ! python3 -c "import ryu" 2>/dev/null; then
    echo -e "${YELLOW}Warning: Ryu not found. Install with: pip install ryu${NC}"
fi

echo -e "${GREEN}Prerequisites OK${NC}"
echo ""

# Function to cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}Cleaning up...${NC}"
    pkill -f "ryu-manager" 2>/dev/null || true
    pkill -f "uvicorn" 2>/dev/null || true
    pkill -f "streamlit" 2>/dev/null || true
    pkill -f "fog_api" 2>/dev/null || true
    sudo pkill -f "mininet" 2>/dev/null || true
    echo -e "${GREEN}Cleanup complete${NC}"
}

trap cleanup EXIT INT TERM

# Start Ryu Controller
echo -e "${BLUE}[1/4] Starting Ryu SDN Controller...${NC}"
cd ryu_controller
ryu-manager controller.py --verbose > ../logs/controller.log 2>&1 &
RYU_PID=$!
cd ..
sleep 3

if ps -p $RYU_PID > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Ryu Controller started (PID: $RYU_PID)${NC}"
    echo -e "  Logs: logs/controller.log"
else
    echo -e "${RED}✗ Failed to start Ryu Controller${NC}"
    exit 1
fi

# Start Fog AI API
echo -e "${BLUE}[2/4] Starting Fog AI API...${NC}"
cd fog_api
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > ../logs/fog_api.log 2>&1 &
API_PID=$!
cd ..
sleep 3

if ps -p $API_PID > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Fog AI API started (PID: $API_PID)${NC}"
    echo -e "  URL: http://localhost:8000"
    echo -e "  Docs: http://localhost:8000/docs"
    echo -e "  Logs: logs/fog_api.log"
else
    echo -e "${RED}✗ Failed to start Fog AI API${NC}"
    exit 1
fi

# Start Dashboard
echo -e "${BLUE}[3/4] Starting Dashboard...${NC}"
cd dashboard
streamlit run app.py --server.port 8501 --server.address 0.0.0.0 > ../logs/dashboard.log 2>&1 &
DASHBOARD_PID=$!
cd ..
sleep 3

if ps -p $DASHBOARD_PID > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Dashboard started (PID: $DASHBOARD_PID)${NC}"
    echo -e "  URL: http://localhost:8501"
    echo -e "  Logs: logs/dashboard.log"
else
    echo -e "${RED}✗ Failed to start Dashboard${NC}"
    exit 1
fi

# Start Mininet Topology
echo -e "${BLUE}[4/4] Starting Mininet Topology...${NC}"
echo -e "${YELLOW}Note: This requires sudo privileges${NC}"
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}System is running!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "Components:"
echo -e "  • Ryu Controller:     http://localhost:6633"
echo -e "  • Fog AI API:         http://localhost:8000"
echo -e "  • API Documentation: http://localhost:8000/docs"
echo -e "  • Dashboard:          http://localhost:8501"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all components${NC}"
echo ""

# Start Mininet (this will block)
cd mininet
sudo python3 topology.py

# If we get here, Mininet exited
echo -e "${YELLOW}Mininet stopped${NC}"
