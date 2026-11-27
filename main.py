"""
OmniGateway Enterprise REST API Server
"""

import logging
from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

from omnigateway.proxy import OmniProxyEngine, ModelNode

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("omnigateway")

app = FastAPI(
    title="OmniGateway AI",
    description="Enterprise-grade unified LLM Gateway, Fallback Chain & Load Balancer",
    version="2.4.0"
)

security = HTTPBearer()

# Initialize default nodes
nodes = [
    ModelNode("openai-gpt4o", "https://api.openai.com/v1/chat/completions", weight=5, api_key="sk-mock"),
    ModelNode("anthropic-claude3", "https://api.anthropic.com/v1/messages", weight=5, api_key="sk-mock"),
    ModelNode("openrouter-free", "https://openrouter.ai/api/v1/chat/completions", weight=10, api_key="sk-mock")
]
proxy_engine = OmniProxyEngine(nodes)

class CompletionRequest(BaseModel):
    model: str = Field(..., description="Target model alias")
    messages: List[Dict[str, str]] = Field(..., description="Chat conversation history")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(1000, gt=0)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "active_nodes": len([n for n in proxy_engine.balancer.nodes if n.is_healthy]),
        "total_nodes": len(proxy_engine.balancer.nodes)
    }

@app.post("/v1/chat/completions")
async def chat_completions(payload: CompletionRequest, credentials: HTTPAuthorizationCredentials = Security(security)):
    try:
        result = await proxy_engine.forward_request(payload.dict())
        return result
    except Exception as e:
        logger.error(f"Gateway routing error: {e}")
        raise HTTPException(status_code=502, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)