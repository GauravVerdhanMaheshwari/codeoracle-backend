import javalang
from typing import List
from app.analyzers.common.schemas import (
    FileAnalysisResult,
    ClassSymbol,
    FunctionSymbol,
    ImportSymbol
)

def analyze_java_code(code_content: str, file_path: str) -> FileAnalysisResult:
    """Parses raw Java source code and maps it to our Common Intermediate Representation (CIR)."""
    try:
        tree = javalang.parse.parse(code_content)
    except Exception as e:
        # Return empty analysis if syntax is invalid or unparseable
        return FileAnalysisResult(file_path=file_path, language="java")

    imports: List[ImportSymbol] = []
    classes: List[ClassSymbol] = []

    # 1. Extract Imports
    if tree.imports:
        for imp in tree.imports:
            imports.append(ImportSymbol(module=imp.path))

    # 2. Extract Classes
    for path, node in tree.filter(javalang.tree.ClassDeclaration):
        class_name = node.name
        
        # Superclass inheritance
        bases = []
        if node.extends:
            bases.append(node.extends.name)

        # Line numbers in javalang node positions
        lineno = node.position.line if node.position else 1
        
        methods: List[FunctionSymbol] = []

        # 3. Extract Methods inside Class
        for method in node.methods:
            method_name = method.name
            method_line = method.position.line if method.position else lineno
            
            # Arguments
            args = [param.name for param in method.parameters]

            # Find Method Invocations (Calls made inside this method)
            calls = []
            if method.body:
                for _, call_node in method.filter(javalang.tree.MethodInvocation):
                    calls.append(call_node.member)

            methods.append(
                FunctionSymbol(
                    name=method_name,
                    docstring=None,
                    lineno=method_line,
                    end_lineno=method_line, # javalang doesn't provide exact end line natively
                    args=args,
                    calls=list(set(calls))
                )
            )

        classes.append(
            ClassSymbol(
                name=class_name,
                docstring=None,
                lineno=lineno,
                end_lineno=lineno,
                bases=bases,
                methods=methods
            )
        )

    return FileAnalysisResult(
        file_path=file_path,
        language="java",
        imports=imports,
        classes=classes,
        functions=[] # Java code methods always belong inside classes
    )