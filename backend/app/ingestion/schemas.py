from pydantic import BaseModel
from typing import List

class FileMetadata(BaseModel):
    relative_path: str
    language: str
    line_count: int
    size_bytes: int

class IngestionResult(BaseModel):
    project_name: str
    primary_language: str
    total_files: int
    total_lines: int
    files: List[FileMetadata]