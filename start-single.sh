#!/bin/bash
set -e

echo "Starting Ollama RunPod Single-Query Handler..."

# Start Ollama service in the background
echo "Starting Ollama service..."
ollama serve &
OLLAMA_PID=$!

# Wait for Ollama to be ready
echo "Waiting for Ollama to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "Ollama is ready!"
        break
    fi
    echo "Waiting... (attempt $i/30)"
    sleep 2
done

# Pull default model if needed
if [ ! -z "$DEFAULT_MODEL" ]; then
    echo "Pulling default model: $DEFAULT_MODEL"
    ollama pull $DEFAULT_MODEL || true
fi

# Start the handler with auto-shutdown enabled
echo "Starting RunPod handler with auto-shutdown..."
export AUTO_SHUTDOWN=true
export SHUTDOWN_DELAY=5

# Run handler and capture its PID
python -u /app/handler.py &
HANDLER_PID=$!

# Monitor for completion or timeout
TIMEOUT=${QUERY_TIMEOUT:-300}  # 5 minutes default timeout
echo "Monitoring for query completion (timeout: ${TIMEOUT}s)..."

# Wait for either handler completion or timeout
timeout $TIMEOUT wait $HANDLER_PID || {
    echo "Timeout reached or query completed. Shutting down..."
    kill $OLLAMA_PID $HANDLER_PID 2>/dev/null || true
    exit 0
}