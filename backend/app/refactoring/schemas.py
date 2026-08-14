from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class RefactorRequest(BaseModel):
    project_name: str
    target_symbol: str  # e.g., "process_payment" or "PaymentHandler"
    user_instruction: Optional[str] = "Modernize to clean, typed Python 3.11+ using modern patterns."
    temperature: Optional[float] = 0.2

class ContextResult(BaseModel):
    target_code: Optional[str] = None
    dependencies: List[str] = []   # Symbols/files this symbol calls
    callers: List[str] = []        # Symbols/files calling this symbol
    vector_snippets: List[Dict[str, Any]] = []

class RefactorResponse(BaseModel):
    target_symbol: str
    refactored_code: str
    explanation: str
    architectural_impact: str
    context_used: ContextResult