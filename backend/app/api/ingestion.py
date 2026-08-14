import traceback
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.ingestion.service import process_zip_upload

router = APIRouter()

@router.post("/upload")
async def upload_repository(
    file: UploadFile = File(...), 
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are accepted")

    contents = await file.read()
    project_name = Path(file.filename).stem

    try:
        result = process_zip_upload(
            file_bytes=contents, 
            db=db, 
            project_name=project_name
        )
        return result
    except Exception as e:
        print("\n" + "="*50)
        print("❌ INGESTION ERROR TRACEBACK:")
        traceback.print_exc()
        print("="*50 + "\n")
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")