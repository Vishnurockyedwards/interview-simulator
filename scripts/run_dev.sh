#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# run_dev.sh - Start backend and frontend development servers
# ---------------------------------------------------------------------------
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

cleanup() {
    echo -e "\n${YELLOW}Shutting down development servers...${NC}"
    if [[ -n "${BACKEND_PID:-}" ]]; then
        kill "$BACKEND_PID" 2>/dev/null || true
        echo -e "${RED}Backend stopped (PID $BACKEND_PID)${NC}"
    fi
    if [[ -n "${FRONTEND_PID:-}" ]]; then
        kill "$FRONTEND_PID" 2>/dev/null || true
        echo -e "${RED}Frontend stopped (PID $FRONTEND_PID)${NC}"
    fi
    exit 0
}

trap cleanup SIGINT SIGTERM

echo -e "${CYAN}=======================================${NC}"
echo -e "${CYAN}  AI Interview Simulator - Dev Mode    ${NC}"
echo -e "${CYAN}=======================================${NC}"
echo ""

# ---------------------------------------------------------------------------
# Backend
# ---------------------------------------------------------------------------
echo -e "${GREEN}Starting backend...${NC}"

if [[ ! -d "$BACKEND_DIR/.venv" ]]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv "$BACKEND_DIR/.venv"
fi

source "$BACKEND_DIR/.venv/bin/activate" 2>/dev/null || source "$BACKEND_DIR/.venv/Scripts/activate" 2>/dev/null

if [[ -f "$BACKEND_DIR/requirements.txt" ]]; then
    echo -e "${YELLOW}Installing backend dependencies...${NC}"
    pip install -q -r "$BACKEND_DIR/requirements.txt"
fi

cd "$BACKEND_DIR"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo -e "${GREEN}Backend running on http://localhost:8000 (PID $BACKEND_PID)${NC}"

# ---------------------------------------------------------------------------
# Frontend
# ---------------------------------------------------------------------------
echo -e "${GREEN}Starting frontend...${NC}"

cd "$FRONTEND_DIR"

if [[ ! -d "node_modules" ]]; then
    echo -e "${YELLOW}Installing frontend dependencies...${NC}"
    npm install
fi

npm run dev &
FRONTEND_PID=$!
echo -e "${GREEN}Frontend running (PID $FRONTEND_PID)${NC}"

# ---------------------------------------------------------------------------
# Wait
# ---------------------------------------------------------------------------
echo ""
echo -e "${CYAN}Both servers are running. Press Ctrl+C to stop.${NC}"
echo -e "${CYAN}  Backend:  http://localhost:8000${NC}"
echo -e "${CYAN}  API Docs: http://localhost:8000/docs${NC}"
echo -e "${CYAN}  Frontend: http://localhost:5173${NC}"
echo ""

wait
