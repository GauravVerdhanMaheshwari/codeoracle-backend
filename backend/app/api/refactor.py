from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.refactoring.schemas import RefactorRequest, RefactorResponse
from app.refactoring.context_builder import build_refactoring_context
from app.refactoring.service import generate_refactored_code

router = APIRouter()

@router.post("/process", response_model=RefactorResponse)
async def refactor_code(request: RefactorRequest, db: Session = Depends(get_db)):
    try:
        context = build_refactoring_context(
            db=db, 
            project_name=request.project_name, 
            target_symbol=request.target_symbol
        )
        result = await generate_refactored_code(request, context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Refactoring failed: {str(e)}")