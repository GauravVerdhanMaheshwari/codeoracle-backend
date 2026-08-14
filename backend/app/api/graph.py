from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.graph.schemas import RepositoryGraph
from app.graph.query_service import GraphQueryService

router = APIRouter()

# In-memory session store for current active repository graph
ACTIVE_GRAPH_STORE: Dict[str, RepositoryGraph] = {}

class GraphQueryRequest(BaseModel):
    graph: RepositoryGraph
    start_node: Optional[str] = None
    end_node: Optional[str] = None

@router.post("/metrics")
def get_graph_metrics(payload: RepositoryGraph):
    service = GraphQueryService(payload)
    return service.get_summary_metrics()

@router.post("/path")
def find_path_between_nodes(payload: GraphQueryRequest):
    if not payload.start_node or not payload.end_node:
        raise HTTPException(status_code=400, detail="start_node and end_node are required")
    
    service = GraphQueryService(payload.graph)
    path = service.find_call_path(payload.start_node, payload.end_node)
    
    if path is None:
        return {"found": False, "path": []}
    return {"found": True, "path": path}