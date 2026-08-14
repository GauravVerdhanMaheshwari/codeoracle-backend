import zipfile
import io
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import Counter
from sqlalchemy.orm import Session

from app.analyzers.python.parser import analyze_python_code
from app.analyzers.java.parser import analyze_java_code
from app.analyzers.common.schemas import FileAnalysisResult
from app.graph.builder import build_repository_graph
from app.ai.vector_service import index_repository_analyses

IGNORED_DIRS = {
    "__pycache__", ".git", ".github", ".vscode", ".idea",
    "venv", ".venv", "env", "node_modules", "dist", "build"
}

IGNORED_EXTENSIONS = {
    ".pyc", ".pyo", ".pyd", ".png", ".jpg", ".jpeg",
    ".gif", ".ico", ".svg", ".zip", ".tar", ".gz"
}

def should_ignore_path(path_str: str) -> bool:
    parts = Path(path_str).parts
    if any(part in IGNORED_DIRS for part in parts):
        return True
    if any(part.startswith('.') for part in parts if part != '.'):
        return True
    if Path(path_str).suffix.lower() in IGNORED_EXTENSIONS:
        return True
    return False

def analyze_file_content(file_path: str, content: str) -> Optional[FileAnalysisResult]:
    ext = Path(file_path).suffix.lower()
    if ext == ".py":
        return analyze_python_code(content, file_path)
    elif ext == ".java":
        return analyze_java_code(content, file_path)
    return None

def process_zip_upload(
    file_bytes: bytes, 
    db: Session = None, 
    project_name: str = "UploadedProject"
) -> Dict[str, Any]:
    files_list: List[Dict[str, Any]] = []
    file_analyses: List[FileAnalysisResult] = []
    lang_counter = Counter()
    total_lines = 0

    with zipfile.ZipFile(io.BytesIO(file_bytes)) as zip_ref:
        infolist = [item for item in zip_ref.infolist() if not item.is_dir() and not should_ignore_path(item.filename)]

        # Infer project name from root directory if project_name is generic
        if infolist and project_name in ("UploadedProject", "Uploaded Repository"):
            first_part = Path(infolist[0].filename).parts[0]
            if len(Path(infolist[0].filename).parts) > 1:
                project_name = first_part

        for item in infolist:
            try:
                content_bytes = zip_ref.read(item.filename)
                content_str = content_bytes.decode('utf-8')
                line_count = len(content_str.splitlines())
            except UnicodeDecodeError:
                content_str = ""
                line_count = 0

            ext = Path(item.filename).suffix.lower()
            language_map = {
                ".py": "python",
                ".java": "java",
                ".json": "json",
                ".md": "markdown",
                ".yml": "yaml",
                ".yaml": "yaml"
            }
            language = language_map.get(ext, "other")
            if language in ["python", "java"]:
                lang_counter[language] += 1

            total_lines += line_count

            # Matches the structure expected by App.tsx
            files_list.append({
                "relative_path": item.filename,
                "language": language,
                "line_count": line_count,
                "size_bytes": item.file_size
            })

            # AST Analysis
            if content_str and language in ["python", "java"]:
                analysis = analyze_file_content(item.filename, content_str)
                if analysis:
                    file_analyses.append(analysis)

    primary_lang = lang_counter.most_common(1)[0][0] if lang_counter else "Unknown"

    repo_graph = build_repository_graph(file_analyses)

    # Safely index vectors if DB session is provided
    total_embeddings = 0
    if db:
        total_embeddings = index_repository_analyses(db, project_name, file_analyses)

    return {
        "project_name": project_name,
        "primary_language": primary_lang,
        "total_files": len(files_list),
        "total_lines": total_lines,
        "analyzed_code_files": len(file_analyses),
        "indexed_chunks": total_embeddings,
        "files": files_list,
        "analyses": [a.model_dump() for a in file_analyses],
        "graph": repo_graph.model_dump()
    }