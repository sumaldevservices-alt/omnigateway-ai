"""
Core High-Performance Async Proxy & Load Balancing Engine
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any
import httpx

logger = logging.getLogger("omnigateway")

class ModelNode:
    def __init__(self, name: str, endpoint: str, weight: int = 1, api_key: str = ""):
        self.name = name
        self.endpoint = endpoint
        self.weight = weight
        self.api_key = api_key
        self.active_requests = 0
        self.failure_count = 0
        self.is_healthy = True

class LoadBalancer:
    def __init__(self, nodes: List[ModelNode]):
        self.nodes = nodes
        self._lock = asyncio.Lock()

    async def get_next_node(self) -> Optional[ModelNode]:
        async with self._lock:
            healthy = [n for n in self.nodes if n.is_healthy]
            if not healthy:
                return None
            # Least connections algorithm
            healthy.sort(key=lambda x: x.active_requests)
            return healthy[0]

class OmniProxyEngine:
    def __init__(self, nodes: List[ModelNode]):
        self.balancer = LoadBalancer(nodes)
        self.client = httpx.AsyncClient(timeout=60.0)

    async def forward_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        start_time = time.time()
        node = await self.balancer.get_next_node()
        if not node:
            raise RuntimeError("No healthy upstream model nodes available")

        node.active_requests += 1
        headers = {
            "Authorization": f"Bearer {node.api_key}",
            "Content-Type": "application/json"
        }

        try:
            response = await self.client.post(node.endpoint, json=payload, headers=headers)
            node.active_requests -= 1
            if response.status_code == 200:
                node.failure_count = 0
                return {
                    "status": 200,
                    "model_used": node.name,
                    "latency_ms": round((time.time() - start_time) * 1000, 2),
                    "data": response.json()
                }
            else:
                node.failure_count += 1
                if node.failure_count >= 3:
                    node.is_healthy = False
                return {
                    "status": response.status_code,
                    "error": response.text,
                    "model_failed": node.name
                }
        except Exception as e:
            node.active_requests -= 1
            node.failure_count += 1
            logger.error(f"Error connecting to node {node.name}: {e}")
            raise