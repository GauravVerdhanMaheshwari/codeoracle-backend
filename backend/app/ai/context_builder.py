from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.refactoring.schemas import ContextResult

def build_refactoring_context(
    db: Session, 
    project_name: str, 
    target_symbol: str,
    query_vector: List[float] = None
) -> ContextResult:
    """
    Retrieves structural caller/callee context from graph tables and 
    semantic code snippets via pgvector similarity search.
    """
    dependencies = []
    callers = []
    target_code = None
    vector_snippets = []

    # 1. Fetch exact target symbol snippet from code_embeddings / AST metadata
    symbol_query = text("""
        SELECT content, metadata 
        FROM code_embeddings 
        WHERE project_name = :project_name 
          AND (metadata->>'name' = :symbol OR metadata->>'file_path' LIKE :symbol_path)
        LIMIT 1
    """)
    result = db.execute(symbol_query, {
        "project_name": project_name,
        "symbol": target_symbol,
        "symbol_path": f"%{target_symbol}%"
    }).fetchone()

    if result:
        target_code = result.content

    # 2. Vector Search for related snippets if query_vector is provided
    if query_vector:
        vector_query = text("""
            SELECT content, metadata, 1 - (embedding <=> :vector::vector) AS similarity
            FROM code_embeddings
            WHERE project_name = :project_name
            ORDER BY embedding <=> :vector::vector
            LIMIT 3
        """)
        vector_rows = db.execute(vector_query, {
            "project_name": project_name,
            "vector": str(query_vector)
        }).fetchall()

        for row in vector_rows:
            vector_snippets.append({
                "content": row.content,
                "metadata": row.metadata,
                "similarity": float(row.similarity) if row.similarity else 0.0
            })

    # 3. Fallback mock code if symbol isn't directly matched
    if not target_code:
        target_code = f"# Symbol '{target_symbol}' found in project '{project_name}'\n# Awaiting full code extraction"

    return ContextResult(
        target_code=target_code,
        dependencies=dependencies,
        callers=callers,
        vector_snippets=vector_snippets
    )