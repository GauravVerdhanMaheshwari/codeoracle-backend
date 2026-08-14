from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.db.models.vector import CodeEmbedding
from app.analyzers.common.schemas import FileAnalysisResult

# Load a lightweight, fast local embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

def generate_embedding(text: str) -> List[float]:
    """Generates a 384-dimensional vector embedding for text."""
    return model.encode(text).tolist()

def index_repository_analyses(db: Session, project_name: str, analyses: List[FileAnalysisResult]):
    """
    Transforms CIR analyses into semantic text chunks, embeds them,
    and stores them in PostgreSQL pgvector.
    """
    # Clear existing embeddings for this project
    db.query(CodeEmbedding).filter(CodeEmbedding.project_name == project_name).delete()
    
    embeddings_to_insert = []

    for file_ast in analyses:
        file_path = file_ast.file_path

        # 1. Embed Standalone Functions
        for func in file_ast.functions:
            entity_id = f"func:{file_path}::{func.name}"
            chunk_text = f"Function: {func.name}\nFile: {file_path}\nArguments: {', '.join(func.args)}\nCalls: {', '.join(func.calls)}"
            vector = generate_embedding(chunk_text)

            embeddings_to_insert.append(
                CodeEmbedding(
                    project_name=project_name,
                    entity_id=entity_id,
                    entity_type="function",
                    file_path=file_path,
                    content=chunk_text,
                    metadata_json={"name": func.name, "args": func.args, "calls": func.calls},
                    embedding=vector
                )
            )

        # 2. Embed Classes
        for cls in file_ast.classes:
            entity_id = f"class:{file_path}::{cls.name}"
            method_names = [m.name for m in cls.methods]
            chunk_text = f"Class: {cls.name}\nFile: {file_path}\nBases: {', '.join(cls.bases)}\nMethods: {', '.join(method_names)}"
            vector = generate_embedding(chunk_text)

            embeddings_to_insert.append(
                CodeEmbedding(
                    project_name=project_name,
                    entity_id=entity_id,
                    entity_type="class",
                    file_path=file_path,
                    content=chunk_text,
                    metadata_json={"name": cls.name, "bases": cls.bases, "methods": method_names},
                    embedding=vector
                )
            )

    db.add_all(embeddings_to_insert)
    db.commit()
    return len(embeddings_to_insert)