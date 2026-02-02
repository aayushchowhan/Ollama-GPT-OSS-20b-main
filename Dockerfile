FROM aayushchowhan/ollama_with_gpt-oss:latest

# Install system dependencies
RUN apk add --no-cache \
    python3 \
    py3-pip \
    build-base \
    python3-dev \
    curl \
    bash

# Upgrade pip, setuptools, and wheel
RUN pip3 install --upgrade pip setuptools wheel

# Set environment variables
ENV OLLAMA_URL=http://localhost:11434
ENV PYTHONUNBUFFERED=1
ENV AUTO_SHUTDOWN=true
ENV SHUTDOWN_DELAY=0

# Create app directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy handler and startup script
COPY handler.py .
COPY start.sh .

# Make start.sh executable
RUN chmod +x ./start.sh

# Expose ports
EXPOSE 11434

# Override entrypoint to use our startup script
ENTRYPOINT ["/bin/sh"]
CMD ["./start.sh"]