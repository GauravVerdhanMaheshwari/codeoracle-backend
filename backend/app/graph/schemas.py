from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class GraphNode(BaseModel):
    id: str = Field(..., description="Unique entity identifier (e.g. 'func:app/routers/auth.py::login')")
    name: str = Field(..., description="Display label (e.g. 'login')")
    type: str = Field(..., description="Node entity type: 'file', 'class', 'function', or 'method'")
    file_path: str = Field(..., description="Path relative to repo root")
    metadata: Dict[str, Any] = Field(default_factory=dict)

class GraphEdge(BaseModel):
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    relation: str = Field(..., description="Relationship type: 'CONTAINS', 'IMPORTS', or 'CALLS'")

class RepositoryGraph(BaseModel):
    nodes: List[GraphNode] = Field(default_factory=list)
    edges: List[GraphEdge] = Field(default_factory=list)