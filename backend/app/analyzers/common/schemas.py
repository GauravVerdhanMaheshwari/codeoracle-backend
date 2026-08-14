from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional, Union

# --- AST Symbol Schemas ---
class ImportSymbol(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    module: Optional[str] = None
    name: Optional[str] = Field(default=None, alias="imported_name")
    alias: Optional[str] = None

class FunctionSymbol(BaseModel):
    name: str
    args: List[str] = []
    calls: List[str] = []

class ClassSymbol(BaseModel):
    name: str
    bases: List[str] = []
    methods: List[Union[str, FunctionSymbol]] = []  # Accepts both string names and full FunctionSymbol objects

# Aliases for backwards/forwards compatibility
ClassInfo = ClassSymbol
FunctionInfo = FunctionSymbol
ImportInfo = ImportSymbol

class FileAnalysisResult(BaseModel):
    file_path: str
    classes: List[ClassSymbol] = []
    functions: List[FunctionSymbol] = []
    imports: List[Union[str, ImportSymbol]] = []

# --- Graph Schemas ---
class GraphNode(BaseModel):
    id: str
    type: str
    name: Optional[str] = None
    path: Optional[str] = None

class GraphLink(BaseModel):
    source: str
    target: str
    relation: Optional[str] = None

class RepositoryGraph(BaseModel):
    nodes: List[Dict[str, Any]] = []
    links: List[Dict[str, Any]] = []