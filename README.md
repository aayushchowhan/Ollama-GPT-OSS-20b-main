# Ollama RunPod Serverless Endpoint

A RunPod serverless endpoint that provides API access to Ollama models using RunPod's queue-based architecture.

## Overview

This endpoint leverages RunPod's serverless infrastructure to provide scalable access to Ollama models. It supports all major Ollama endpoints through a simple JSON-based request structure.

### Key Features

- ✅ **Queue-based architecture** - Supports synchronous (`/runsync`) and asynchronous (`/run`) requests
- ✅ **All Ollama endpoints** - `/api/generate`, `/api/chat`, `/api/tags`, `/api/pull`
- ✅ **Error handling** - Comprehensive error responses with meaningful messages
- ✅ **Environment configuration** - Configurable Ollama URL via environment variables
- ✅ **Health monitoring** - Check endpoint status and worker availability
- ✅ **Job management** - Cancel, retry, or purge jobs as needed

## How Requests Work

### Sync vs. Async

- **`/runsync`**: Synchronous request - client waits for completion (max 1-5 minutes)
  - Best for quick responses and interactive applications
  - Returns results immediately when job completes
  - Results available for 1 minute by default

- **`/run`**: Asynchronous request - job processed in background
  - Best for long-running tasks
  - Returns job ID immediately
  - Retrieve results using `/status/{job_id}`
  - Results available for 30 minutes after completion

### Request Input Structure

All requests must include a JSON object with the `input` key containing:

```json
{
  "input": {
    "endpoint": "/api/generate",
    "method": "POST",
    "data": {
      "model": "gpt-oss",
      "prompt": "Hello, how are you?",
      "stream": false
    }
  }
}
```

Required fields:
- `endpoint` - Ollama API endpoint to call
- `method` - HTTP method: `GET` or `POST`
- `data` - Request payload (required for POST, optional for GET)

## Operation Reference

### /runsync - Synchronous Request

Submit a synchronous job and wait for complete results in a single response.

**Best for:** Quick responses, interactive applications, shorter tasks

**cURL Example:**
```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/runsync \
  --header "authorization: $RUNPOD_API_KEY" \
  --header "content-type: application/json" \
  --data '{
    "input": {
      "endpoint": "/api/generate",
      "method": "POST",
      "data": {
        "model": "gpt-oss",
        "prompt": "Write a hello world program",
        "stream": false
      }
    }
  }'
```

**Response (when complete):**
```json
{
  "delayTime": 824,
  "executionTime": 3391,
  "id": "sync-79164ff4-d212-44bc-9fe3-389e199a5c15",
  "output": {
    "model": "gpt-oss",
    "created_at": "2024-02-01T13:00:00Z",
    "response": "Here's a hello world program in Python:\n\nprint('Hello, world!')"
  },
  "status": "COMPLETED"
}
```

### /run - Asynchronous Request

Submit an asynchronous job that processes in the background.

**Best for:** Long-running tasks, batch processing, background jobs

**cURL Example:**
```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/run \
  --header "authorization: $RUNPOD_API_KEY" \
  --header "content-type: application/json" \
  --data '{
    "input": {
      "endpoint": "/api/chat",
      "method": "POST",
      "data": {
        "model": "gpt-oss",
        "messages": [
          {"role": "user", "content": "What is the capital of France?"}
        ],
        "stream": false
      }
    }
  }'
```

**Response (immediate):**
```json
{
  "id": "eaebd6e7-6a92-4bb8-a911-f996ac5ea99d",
  "status": "IN_QUEUE"
}
```

### /status - Check Job Status

Check the current state and results of a submitted job.

**cURL Example:**
```bash
curl --request GET \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/status/eaebd6e7-6a92-4bb8-a911-f996ac5ea99d \
  --header "authorization: $RUNPOD_API_KEY"
```

**Response (when completed):**
```json
{
  "delayTime": 31618,
  "executionTime": 1437,
  "id": "eaebd6e7-6a92-4bb8-a911-f996ac5ea99d",
  "output": {
    "message": {
      "role": "assistant",
      "content": "The capital of France is Paris."
    }
  },
  "status": "COMPLETED"
}
```

**Possible statuses:**
- `IN_QUEUE` - Waiting for worker availability
- `IN_PROGRESS` - Currently being processed
- `COMPLETED` - Job finished successfully
- `FAILED` - Job encountered an error
- `CANCELLED` - Job was canceled

### /health - Endpoint Health

Get operational status of your endpoint including worker and job statistics.

**cURL Example:**
```bash
curl --request GET \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/health \
  --header "authorization: $RUNPOD_API_KEY"
```

**Response:**
```json
{
  "jobs": {
    "completed": 42,
    "failed": 2,
    "inProgress": 1,
    "inQueue": 5,
    "retried": 0
  },
  "workers": {
    "idle": 2,
    "running": 1
  }
}
```

### /cancel - Cancel a Job

Stop a job that is in progress or waiting in the queue.

**cURL Example:**
```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/cancel/eaebd6e7-6a92-4bb8-a911-f996ac5ea99d \
  --header "authorization: $RUNPOD_API_KEY"
```

**Response:**
```json
{
  "id": "eaebd6e7-6a92-4bb8-a911-f996ac5ea99d",
  "status": "CANCELLED"
}
```

### /retry - Retry Failed Job

Requeue a failed or timed-out job with the same parameters.

**cURL Example:**
```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/retry/eaebd6e7-6a92-4bb8-a911-f996ac5ea99d \
  --header "authorization: $RUNPOD_API_KEY"
```

**Response:**
```json
{
  "id": "eaebd6e7-6a92-4bb8-a911-f996ac5ea99d",
  "status": "IN_QUEUE"
}
```

### /purge-queue - Clear Queue

Remove all pending jobs from the queue.

**cURL Example:**
```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/purge-queue \
  --header "authorization: $RUNPOD_API_KEY"
```

**Response:**
```json
{
  "removed": 5,
  "status": "completed"
}
```

## Usage Examples

### Example 1: Text Generation (Sync)

Generate text using the Ollama model:

```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/runsync \
  --header "authorization: $RUNPOD_API_KEY" \
  --header "content-type: application/json" \
  --data '{
    "input": {
      "endpoint": "/api/generate",
      "method": "POST",
      "data": {
        "model": "gpt-oss",
        "prompt": "Explain quantum computing in simple terms",
        "stream": false
      }
    }
  }'
```

### Example 2: Chat Completion (Sync)

Have a conversation with the model:

```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/runsync \
  --header "authorization: $RUNPOD_API_KEY" \
  --header "content-type: application/json" \
  --data '{
    "input": {
      "endpoint": "/api/chat",
      "method": "POST",
      "data": {
        "model": "gpt-oss",
        "messages": [
          {"role": "system", "content": "You are a helpful assistant."},
          {"role": "user", "content": "Write a Python function to calculate factorial"}
        ],
        "stream": false
      }
    }
  }'
```

### Example 3: List Available Models

Get all available models:

```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/runsync \
  --header "authorization: $RUNPOD_API_KEY" \
  --header "content-type: application/json" \
  --data '{
    "input": {
      "endpoint": "/api/tags",
      "method": "GET"
    }
  }'
```

### Example 4: Pull a New Model (Async)

Download a model in the background:

```bash
curl --request POST \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/run \
  --header "authorization: $RUNPOD_API_KEY" \
  --header "content-type: application/json" \
  --data '{
    "input": {
      "endpoint": "/api/pull",
      "method": "POST",
      "data": {
        "name": "mistral"
      }
    }
  }'
```

Then check status:
```bash
curl --request GET \
  --url https://api.runpod.io/v2/$ENDPOINT_ID/status/YOUR_JOB_ID \
  --header "authorization: $RUNPOD_API_KEY"
```

## Advanced Options

### Webhook Notifications

Receive a POST request when your job completes:

```json
{
  "input": {
    "endpoint": "/api/generate",
    "method": "POST",
    "data": {
      "model": "gpt-oss",
      "prompt": "Hello",
      "stream": false
    }
  },
  "webhook": "https://your-webhook-url.com/callback"
}
```

### Execution Policies

Control job execution behavior:

```json
{
  "input": {...},
  "policy": {
    "executionTimeout": 900000,
    "lowPriority": false,
    "ttl": 3600000
  }
}
```

Options:
- `executionTimeout` - Maximum runtime in milliseconds (default: 600000 / 10 min)
- `lowPriority` - Won't trigger worker scaling (default: false)
- `ttl` - Maximum job lifetime in milliseconds (default: 86400000 / 24 hours)

## Deployment

### 1. Build Docker Image

```bash
docker build -t ollama-runpod .
```

### 2. Push to Registry

```bash
docker tag ollama-runpod your-registry/ollama-runpod:latest
docker push your-registry/ollama-runpod:latest
```

### 3. Create RunPod Endpoint

1. Go to RunPod Console → Serverless
2. Click "Create Endpoint"
3. Select your pushed image
4. Configure settings:
   - **Min Workers**: 1
   - **Max Workers**: 3 (adjust based on needs)
   - **Idle Timeout**: 5 minutes
   - **Environment Variables**:
     - `OLLAMA_URL=http://localhost:11434`
     - `DEFAULT_MODEL=gpt-oss`
5. Deploy

## Environment Variables

Set these in your RunPod endpoint configuration:

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_URL` | URL where Ollama is running | `http://localhost:11434` |
| `DEFAULT_MODEL` | Model to pull on startup | `gpt-oss` |
| `PYTHONUNBUFFERED` | Python output buffering | `1` |

## Error Handling

Common HTTP status codes:

| Status | Meaning | Solution |
|--------|---------|----------|
| 200 | Success | Request processed successfully |
| 400 | Bad Request | Check input format and required fields |
| 401 | Unauthorized | Verify API key is correct |
| 404 | Not Found | Check endpoint ID |
| 429 | Too Many Requests | Implement backoff retry logic |
| 500 | Internal Error | Check endpoint logs, retry the job |
| 503 | Service Unavailable | Ollama service not running |
| 504 | Timeout | Job exceeded 300 second timeout |

### Error Response Example

```json
{
  "status": "FAILED",
  "error": "Connection error - Cannot reach Ollama at http://localhost:11434"
}
```

## Rate Limits

| Operation | Rate Limit | Concurrent Limit |
|-----------|-----------|-----------------|
| `/runsync` | 2000 req/10s | 400 concurrent |
| `/run` | 1000 req/10s | 200 concurrent |
| `/status` | 2000 req/10s | 400 concurrent |
| `/cancel` | 100 req/10s | 20 concurrent |

## Best Practices

1. **Use `/runsync` for quick tasks** - Less than a few seconds
2. **Use `/run` for long tasks** - Model downloads, large generation jobs
3. **Implement polling with backoff** - When checking job status
4. **Use webhooks** - Instead of polling for better efficiency
5. **Cancel unneeded jobs** - To free up resources and reduce costs
6. **Set execution timeouts** - In job policies to prevent runaway costs
7. **Monitor endpoint health** - Use `/health` regularly to detect issues
8. **Implement error handling** - All API calls can fail

## Local Testing

Test the endpoint locally before deployment:

```bash
docker build -t ollama-runpod .
docker run -it \
  -e OLLAMA_URL=http://localhost:11434 \
  -e DEFAULT_MODEL=gpt-oss \
  ollama-runpod
```

## Files

- `handler.py` - Main RunPod serverless handler
- `start.sh` - Startup script that initializes Ollama and handler
- `requirements.txt` - Python dependencies
- `Dockerfile` - Docker image configuration
- `README.md` - This documentation

## Support

For issues or questions:
1. Check RunPod endpoint logs in the console
2. Verify Ollama is running with `/health` check
3. Review error messages in API responses
4. Check that required environment variables are set
