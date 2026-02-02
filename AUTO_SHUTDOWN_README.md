# Auto-Shutdown Configuration

This implementation provides several ways to automatically shut down the Docker container after processing a user query.

## Methods Available

### 1. Environment Variable Controlled (Recommended)

Set environment variables when running the container:

```bash
# Enable auto-shutdown with 5-second delay
docker run -e AUTO_SHUTDOWN=true -e SHUTDOWN_DELAY=5 your-image:latest

# Enable auto-shutdown with custom delay
docker run -e AUTO_SHUTDOWN=true -e SHUTDOWN_DELAY=10 your-image:latest

# Disable auto-shutdown (default behavior)
docker run -e AUTO_SHUTDOWN=false your-image:latest
```

### 2. Pre-configured Auto-Shutdown Dockerfile

Build and run using the auto-shutdown Dockerfile:

```bash
# Build with auto-shutdown enabled by default
docker build -f Dockerfile.auto-shutdown -t ollama-auto-shutdown .

# Run the auto-shutdown version
docker run ollama-auto-shutdown
```

### 3. Single-Query Mode

For containers that should handle exactly one query then shut down:

```bash
# Build with single-query startup script
docker run --rm -v $(pwd)/start-single.sh:/app/start-single.sh:ro \
    --entrypoint /app/start-single.sh your-image:latest
```

## How It Works

1. **Query Processing**: The handler processes the incoming request normally
2. **Auto-Shutdown Trigger**: After successful completion (`status: "COMPLETED"`), if auto-shutdown is enabled, a background thread starts
3. **Grace Period**: The container waits for the specified `SHUTDOWN_DELAY` (default 5 seconds)
4. **Clean Shutdown**: 
   - First attempts graceful shutdown of Ollama (`pkill -TERM ollama`)
   - Waits 2 seconds for clean exit
   - Forces container exit (`os._exit(0)`)

## Environment Variables

- `AUTO_SHUTDOWN`: Set to `"true"` to enable auto-shutdown (default: `"false"`)
- `SHUTDOWN_DELAY`: Number of seconds to wait before shutdown (default: `5`)
- `QUERY_TIMEOUT`: Maximum time to wait for query completion in single-query mode (default: `300` seconds)

## RunPod Integration

When using with RunPod serverless:

```python
# The handler will automatically shut down after processing
# No additional configuration needed if AUTO_SHUTDOWN=true is set
```

## Safety Features

- Only triggers shutdown on successful completion (`status: "COMPLETED"`)
- Includes grace period for response transmission
- Graceful Ollama service termination
- Thread-safe implementation
- No shutdown on errors (keeps container running for debugging)

## Troubleshooting

If the container doesn't shut down:
1. Check that `AUTO_SHUTDOWN=true` is set
2. Verify the query completed successfully
3. Check container logs for shutdown messages
4. Ensure no other processes are keeping the container alive