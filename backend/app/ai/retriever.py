from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.db.models.vector import CodeEmbedding
from app.ai.vector_service import generate_embedding

def search_similar_code(db: Session, project_name: str, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Generates embedding for incoming natural language query and performs 
    nearest-neighbor vector search in pgvector using L2 distance.
    """
    query_vector = generate_embedding(query)

    # Perform vector distance calculation in PostgreSQL
    results = (
        db.query(CodeEmbedding)
        .filter(CodeEmbedding.project_name == project_name)
        .order_by(CodeEmbedding.embedding.l2_distance(query_vector))
        .limit(top_k)
        .all()
    )

    return [
        {
            "entity_id": item.entity_id,
            "entity_type": item.entity_type,
            "file_path": item.file_path,
            "content": item.content,
            "metadata": item.metadata_json
        }
        for item in results
    ]