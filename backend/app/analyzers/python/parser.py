import ast
from typing import List
from app.analyzers.common.schemas import (
    FileAnalysisResult,
    ClassSymbol,
    FunctionSymbol,
    ImportSymbol
)

class CallVisitor(ast.NodeVisitor):
    """Walks a function's AST body to find all function/method calls made inside it."""
    def __init__(self):
        self.calls: List[str] = []

    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Name):
            # Direct function call like print() or my_func()
            self.calls.append(node.func.id)
        elif isinstance(node.func, ast.Attribute):
            # Method call like obj.method() or os.getenv()
            self.calls.append(node.func.attr)
        self.generic_visit(node)


class PythonASTVisitor(ast.NodeVisitor):
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.imports: List[ImportSymbol] = []
        self.classes: List[ClassSymbol] = []
        self.functions: List[FunctionSymbol] = []

    def _extract_function_info(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> FunctionSymbol:
        docstring = ast.get_docstring(node)
        args = [arg.arg for arg in node.args.args]

        # Find function calls inside this function
        call_visitor = CallVisitor()
        call_visitor.visit(node)

        return FunctionSymbol(
            name=node.name,
            docstring=docstring,
            lineno=node.lineno,
            end_lineno=node.end_lineno or node.lineno,
            args=args,
            calls=list(set(call_visitor.calls)) # Unique function call names
        )

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.imports.append(ImportSymbol(module=alias.name))
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        module = node.module or ""
        for alias in node.names:
            self.imports.append(ImportSymbol(module=module, imported_name=alias.name))
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef):
        docstring = ast.get_docstring(node)
        bases = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                bases.append(base.id)
            elif isinstance(base, ast.Attribute):
                bases.append(base.attr)

        methods = []
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.append(self._extract_function_info(item))

        self.classes.append(
            ClassSymbol(
                name=node.name,
                docstring=docstring,
                lineno=node.lineno,
                end_lineno=node.end_lineno or node.lineno,
                bases=bases,
                methods=methods
            )
        )
        # Note: We do NOT call generic_visit here to avoid treating class methods 
        # as top-level standalone functions.

    def visit_FunctionDef(self, node: ast.FunctionDef):
        # Top-level standalone function
        self.functions.append(self._extract_function_info(node))

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        # Top-level standalone async function
        self.functions.append(self._extract_function_info(node))


def analyze_python_code(code_content: str, file_path: str) -> FileAnalysisResult:
    """Parses raw Python code string and returns structured AST analysis."""
    try:
        tree = ast.parse(code_content)
        visitor = PythonASTVisitor(file_path)
        visitor.visit(tree)
        return FileAnalysisResult(
            file_path=file_path,
            language="python",
            imports=visitor.imports,
            classes=visitor.classes,
            functions=visitor.functions
        )
    except SyntaxError as e:
        # Handle malformed or unparseable code gracefully
        return FileAnalysisResult(
            file_path=file_path,
            language="python"
        )