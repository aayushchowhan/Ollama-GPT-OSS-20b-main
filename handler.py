import os
import requests
import runpod
import signal
import sys
from typing import Any, Dict

# Get Ollama URL from environment variable
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

# Auto-shutdown configuration
AUTO_SHUTDOWN = os.getenv("AUTO_SHUTDOWN", "false").lower() == "true"
SHUTDOWN_DELAY = int(os.getenv("SHUTDOWN_DELAY", "0"))  # 0 = immediate shutdown

def handler(job: Dict[str, Any]) -> Dict[str, Any]:
    """
    RunPod serverless handler for Ollama API
    
    Supports:
    - /api/generate: Text generation
    - /api/chat: Chat completion
    - /api/tags: List available models
    - /api/pull: Download/pull models
    
    Input structure:
    {
        "endpoint": "/api/generate",  # Required
        "method": "GET",              # GET or POST
        "data": {...}                 # Request payload (for POST)
    }
    """
    try:
        job_input = job["input"]
        
        # Validate required parameters
        if "endpoint" not in job_input:
            return {
                "error": "Missing required parameter: 'endpoint'",
                "status": "FAILED"
            }
        
        # Extract parameters
        endpoint = job_input.get("endpoint")
        method = job_input.get("method", "POST").upper()
        data = job_input.get("data", {})
        
        # Validate HTTP method
        if method not in ["GET", "POST"]:
            return {
                "error": f"Unsupported HTTP method: {method}. Use GET or POST.",
                "status": "FAILED"
            }
        
        # Construct full URL
        url = f"{OLLAMA_URL}{endpoint}"
        
        # Make request to Ollama
        if method == "GET":
            response = requests.get(url, timeout=300)
        else:  # POST
            response = requests.post(url, json=data, timeout=300)
        
        # Process response
        if response.status_code == 200:
            try:
                result = response.json()
                # Clean up unnecessary fields from response
                cleaned_result = clean_response(result, endpoint)
            except Exception:
                cleaned_result = response.text
            
            # Schedule shutdown if enabled
            if AUTO_SHUTDOWN:
                schedule_shutdown()
            
            return {
                "status": "COMPLETED",
                "output": cleaned_result
            }
        else:
            return {
                "status": "FAILED",
                "error": f"HTTP {response.status_code}: {response.text}"
            }
            
    except requests.exceptions.Timeout:
        return {
            "status": "FAILED",
            "error": "Request timeout - Ollama service may be unavailable. Job exceeded 300 seconds."
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "FAILED",
            "error": f"Connection error - Cannot reach Ollama at {OLLAMA_URL}. Ensure Ollama service is running."
        }
    except KeyError as e:
        return {
            "status": "FAILED",
            "error": f"Invalid job structure: Missing key {str(e)}"
        }
    except Exception as e:
        return {
            "status": "FAILED",
            "error": f"Internal error: {str(e)}"
        }

def schedule_shutdown():
    """
    Schedule immediate container shutdown
    """
    import threading
    import time
    
    def immediate_shutdown():
        if SHUTDOWN_DELAY > 0:
            print(f"Auto-shutdown initiated. Shutting down in {SHUTDOWN_DELAY} seconds...")
            time.sleep(SHUTDOWN_DELAY)
        else:
            print("Auto-shutdown initiated. Immediate shutdown...")
            time.sleep(0.1)  # Minimal delay to ensure response is sent
        
        print("Shutting down container...")
        # Quick shutdown
        os.system("pkill -9 ollama")  # Force kill for faster shutdown
        os._exit(0)  # Immediate exit
    
    # Start shutdown in background thread
    shutdown_thread = threading.Thread(target=immediate_shutdown, daemon=True)
    shutdown_thread.start()

def clean_response(result: Dict[str, Any], endpoint: str) -> Dict[str, Any]:
    """
    Clean up Ollama response by removing unnecessary fields
    """
    if endpoint == "/api/generate":
        # For generation, keep only useful fields
        return {
            "model": result.get("model"),
            "response": result.get("response"),
            "created_at": result.get("created_at"),
            "done": result.get("done"),
            "eval_count": result.get("eval_count"),
            "prompt_eval_count": result.get("prompt_eval_count"),
            "total_duration": result.get("total_duration"),
        }
    elif endpoint == "/api/chat":
        # For chat, keep message and metadata
        return {
            "model": result.get("model"),
            "message": result.get("message"),
            "created_at": result.get("created_at"),
            "done": result.get("done"),
            "eval_count": result.get("eval_count"),
            "prompt_eval_count": result.get("prompt_eval_count"),
            "total_duration": result.get("total_duration"),
        }
    elif endpoint == "/api/tags":
        # For tags, return as-is (list of models)
        return result
    elif endpoint == "/api/pull":
        # For pull, keep status and digest
        return {
            "status": result.get("status"),
            "digest": result.get("digest"),
            "total": result.get("total"),
            "completed": result.get("completed"),
        }
    else:
        # For other endpoints, return full response
        return result

# RunPod serverless handler configuration
# - return_aggregate_stream: False (we don't use streaming)
# - send_status_on_complete: True (send status when job completes)
runpod.serverless.start({
    "handler": handler,
    "return_aggregate_stream": False,
    "send_status_on_complete": True
})
