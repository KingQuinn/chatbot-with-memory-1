#!/bin/bash
set -e

echo "Starting Ollama..."
if ! pgrep -x "ollama" > /dev/null; then
    nohup ollama serve > logs/ollama.log 2>&1 &
    sleep 2
else
    echo "Ollama already running."
fi

echo "Starting Qdrant (Docker)..."
docker-compose up -d

echo "Starting FastAPI app..."
mkdir -p logs
nohup uvicorn app.main:app --reload > logs/app.log 2>&1 &
echo $! > .app.pid

echo ""
echo "All services started."
echo "App:    http://localhost:8000"
echo "Logs:   tail -f logs/app.log"
echo "Stop:   ./stop.sh"
