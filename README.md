# OmniGateway AI 🚀

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg?logo=docker)](https://www.docker.com/)
[![Status: Production Ready](https://img.shields.io/badge/Status-Production%20Ready-success.svg)]()

**OmniGateway AI** is a lightning-fast, production-grade enterprise LLM gateway, intelligent load balancer, and multi-provider fallback router built on **FastAPI** and **AsyncIO**. Designed for high-throughput AI engineering teams requiring 99.99% uptime across heterogeneous LLM providers (OpenAI, Anthropic, OpenRouter, DeepSeek, Local VLLM).

---

## 🏗️ Architecture & Core Features

```
+-------------------------------------------------------------+
|                        Client Request                        |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                    OmniGateway Proxy Engine                 |
|  - JWT & API Key Auth  - Rate Limiting  - Prometheus Metrics|
+------------------------------+------------------------------+
                               |
        +----------------------+----------------------+
        |                      |                      |
        v                      v                      v
+---------------+      +---------------+      +---------------+
| OpenAI GPT-4o |      | Anthropic Cl3 |      | OpenRouter LLM|
+---------------+      +---------------+      +---------------+
```

### Key Capabilities
- **Intelligent Least-Connections Load Balancing**: Dynamically routes traffic to the healthiest and least loaded model endpoints.
- **Automated Circuit Breaking & Failover**: Automatically detects upstream degradation (HTTP 5xx, timeouts) and shifts traffic to backup models instantly.
- **Unified OpenAI-Compatible API Schema**: Drop-in replacement for OpenAI endpoints; query any model through a single uniform interface.
- **Enterprise Observability**: Built-in Prometheus metrics, structured JSON logging, and request tracing latency breakdown.
- **Async High Concurrency**: Non-blocking asynchronous networking powered by `httpx` and `asyncio`.

---

## 📂 Project Structure

```
omnigateway-ai/
├── omnigateway/
│   ├── __init__.py
│   ├── proxy.py           # Core load balancing & proxy engine
│   ├── auth.py            # Security & token management
│   ├── metrics.py         # Prometheus metrics collectors
│   └── rate_limiter.py    # Redis-backed distributed rate limiter
├── tests/
│   ├── test_proxy.py      # Async unit tests for load balancer
│   └── test_api.py        # Integration tests for FastAPI endpoints
├── Dockerfile             # Production multi-stage Docker container
├── docker-compose.yml     # Multi-service stack (Gateway + Redis + Prometheus)
├── main.py                # ASGI application entrypoint
├── requirements.txt       # Python dependencies
└── README.md              # Comprehensive documentation
```

---

## ⚡ Quick Start

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/sumaldevservices-alt/omnigateway-ai.git
cd omnigateway-ai
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the root directory:
```env
PORT=8000
WORKERS=4
OPENAI_API_KEY=sk-proj-...
ANTHROPIC_API_KEY=sk-ant-...
OPENROUTER_API_KEY=sk-or-...
REDIS_URL=redis://localhost:6379/0
```

### 3. Run the Development Server
```bash
python main.py
```
Or via Uvicorn directly:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🐳 Docker Deployment

Run the complete production stack with Docker Compose:

```bash
docker-compose up --build -d
```

---

## 📡 API Usage Example

Send a chat completion request to the gateway:

```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
     -H "Authorization: Bearer test-token" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "openrouter-free",
       "messages": [
         {"role": "system", "content": "You are a helpful enterprise assistant."},
         {"role": "user", "content": "Hello, explain microservices in one sentence."}
       ],
       "temperature": 0.5,
       "max_tokens": 150
     }'
```

### Response Format
```json
{
  "status": 200,
  "model_used": "openrouter-free",
  "latency_ms": 342.18,
  "data": {
    "choices": [
      {
        "message": {
          "role": "assistant",
          "content": "Microservices are an architectural style that structures an application as a collection of loosely coupled, independently deployable services."
        }
      }
    ]
  }
}
```

---

## 🛡️ Testing

Run the test suite using `pytest`:
```bash
pytest -v --asyncio-mode=auto
```

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.