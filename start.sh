#!/bin/bash
set -e

echo "Starting Ollama RunPod Serverless Handler..."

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

# Start the handler
echo "Starting RunPod handler..."
python -u /app/handler.py

# Keep the container running
wait $OLLAMA_PID
