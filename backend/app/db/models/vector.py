from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, func
from pgvector.sqlalchemy import Vector
from app.core.database import Base

class CodeEmbedding(Base):
    __tablename__ = "code_embeddings"

    id = Column(Integer, primary_key=True, index=True)
    project_name = Column(String, index=True)
    entity_id = Column(String, index=True)  # Matches GraphNode ID (e.g. "func:auth.py::login")
    entity_type = Column(String)            # "function", "class", "file"
    file_path = Column(String)
    content = Column(Text)                  # Raw source snippet / summary
    metadata_json = Column(JSON)            # Args, lineno, callers, imports
    
    # 384 dimensions for all-MiniLM-L6-v2 (fast, low memory)
    embedding = Column(Vector(384))
    created_at = Column(DateTime, server_default=func.now())