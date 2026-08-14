from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.ai.retriever import search_similar_code
from app.ai.context_builder import assemble_rag_context

router = APIRouter()

class SearchQueryRequest(BaseModel):
    project_name: str = "TicketChatbot-main"
    query: str
    top_k: int = 5

class RefactorContextRequest(BaseModel):
    project_name: str = "TicketChatbot-main"
    query: str
    target_entity_id: str | None = None

@router.post("/search")
def search_codebase(payload: SearchQueryRequest, db: Session = Depends(get_db)):
    results = search_similar_code(
        db=db,
        project_name=payload.project_name,
        query=payload.query,
        top_k=payload.top_k
    )
    return {"query": payload.query, "results": results}

@router.post("/build-context")
def build_llm_context(payload: RefactorContextRequest, db: Session = Depends(get_db)):
    context_payload = assemble_rag_context(
        db=db,
        project_name=payload.project_name,
        query=payload.query
    )
    return context_payload