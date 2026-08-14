from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.ai.retriever import search_similar_code
from app.graph.builder import repo_graph_instance

def assemble_rag_context(db: Session, project_name: str, query: str, top_k: int = 3) -> Dict[str, Any]:
    vector_matches = search_similar_code(db, project_name, query, top_k=top_k)
    assembled_context = []

    # Get the NetworkX graph safely if present
    nx_graph = getattr(repo_graph_instance, "graph", None)

    for match in vector_matches:
        entity_id = match["entity_id"]
        entity_type = match["entity_type"]
        file_path = match["file_path"]

        neighbors = {"used_by_or_contained_in": [], "calls_or_depends_on": []}

        if nx_graph is not None and nx_graph.has_node(entity_id):
            predecessors = list(nx_graph.predecessors(entity_id))
            successors = list(nx_graph.successors(entity_id))
            neighbors = {
                "used_by_or_contained_in": predecessors,
                "calls_or_depends_on": successors
            }

        assembled_context.append({
            "entity_id": entity_id,
            "type": entity_type,
            "file": file_path,
            "summary": match["content"],
            "metadata": match["metadata"],
            "graph_connections": neighbors
        })

    return {
        "query": query,
        "project_name": project_name,
        "context_blocks": assembled_context
    }