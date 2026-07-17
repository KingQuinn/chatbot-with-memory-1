#!/bin/bash

if [ -f .app.pid ]; then
    kill $(cat .app.pid) 2>/dev/null && echo "Stopped FastAPI app."
    rm .app.pid
fi

docker-compose down
echo "Stopped Qdrant."

echo "Note: Ollama left running (shared across projects). Stop manually with: pkill ollama"
