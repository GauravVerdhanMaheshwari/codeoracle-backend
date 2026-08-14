from fastapi import APIRouter
from pydantic import BaseModel
from app.analyzers.python.parser import analyze_python_code
from app.analyzers.java.parser import analyze_java_code
from app.analyzers.common.schemas import FileAnalysisResult

router = APIRouter()

class CodeParseRequest(BaseModel):
    code: str
    file_path: str = "example.py"

@router.post("/parse/python", response_model=FileAnalysisResult)
def parse_python_snippet(payload: CodeParseRequest):
    return analyze_python_code(payload.code, payload.file_path)

@router.post("/parse/java", response_model=FileAnalysisResult)
def parse_java_snippet(payload: CodeParseRequest):
    return analyze_java_code(payload.code, payload.file_path)