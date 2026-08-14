import networkx as nx
from typing import List, Dict, Any
from app.analyzers.common.schemas import FileAnalysisResult, RepositoryGraph

class RepositoryGraphBuilder:
    def __init__(self):
        self.graph = nx.DiGraph()

    def set_graph(self, nx_graph: nx.DiGraph):
        self.graph = nx_graph

    def model_dump(self) -> Dict[str, Any]:
        nodes = [{"id": n, **self.graph.nodes[n]} for n in self.graph.nodes()]
        links = [{"source": u, "target": v, **self.graph.edges[u, v]} for u, v in self.graph.edges()]
        
        # Returns validated dict via Pydantic model
        return RepositoryGraph(nodes=nodes, links=links).model_dump()

# Singleton instance
repo_graph_instance = RepositoryGraphBuilder()

def build_repository_graph(file_analyses: List[FileAnalysisResult]) -> RepositoryGraphBuilder:
    G = nx.DiGraph()

    for analysis in file_analyses:
        file_node = f"file:{analysis.file_path}"
        G.add_node(file_node, type="file", path=analysis.file_path)

        for cls in analysis.classes:
            class_node = f"class:{analysis.file_path}::{cls.name}"
            G.add_node(class_node, type="class", name=cls.name)
            G.add_edge(file_node, class_node, relation="contains")

            for method in cls.methods:
                method_name = method.name if hasattr(method, "name") else str(method)
                method_node = f"func:{analysis.file_path}::{cls.name}.{method_name}"
                G.add_node(method_node, type="method", name=method_name)
                G.add_edge(class_node, method_node, relation="contains")

        for func in analysis.functions:
            func_node = f"func:{analysis.file_path}::{func.name}"
            G.add_node(func_node, type="function", name=func.name)
            G.add_edge(file_node, func_node, relation="contains")

    repo_graph_instance.set_graph(G)
    return repo_graph_instance