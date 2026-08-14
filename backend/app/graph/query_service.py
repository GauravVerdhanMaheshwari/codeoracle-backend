import networkx as nx
from typing import List, Dict, Any, Optional
from app.graph.schemas import RepositoryGraph

class GraphQueryService:
    def __init__(self, repo_graph: RepositoryGraph):
        self.repo_graph = repo_graph
        self.nx_graph = nx.DiGraph()
        self._populate_graph()

    def _populate_graph(self):
        """Populates the NetworkX DiGraph from repository nodes and edges."""
        for node in self.repo_graph.nodes:
            self.nx_graph.add_node(
                node.id,
                name=node.name,
                type=node.type,
                file_path=node.file_path,
                **node.metadata
            )

        for edge in self.repo_graph.edges:
            self.nx_graph.add_edge(
                edge.source,
                edge.target,
                relation=edge.relation
            )

    def get_summary_metrics(self) -> Dict[str, Any]:
        """Calculates architectural graph statistics."""
        return {
            "total_nodes": self.nx_graph.number_of_nodes(),
            "total_edges": self.nx_graph.number_of_edges(),
            "is_directed_acyclic": nx.is_directed_acyclic_graph(self.nx_graph),
            "density": round(nx.density(self.nx_graph), 4)
        }

    def find_dependencies_of(self, node_id: str) -> List[str]:
        """Finds all direct and indirect downstream nodes dependent on a given node."""
        if node_id not in self.nx_graph:
            return []
        return list(nx.descendants(self.nx_graph, node_id))

    def find_call_path(self, start_node_id: str, end_node_id: str) -> Optional[List[str]]:
        """Finds the shortest call/dependency path between two code entities."""
        try:
            return nx.shortest_path(self.nx_graph, source=start_node_id, target=end_node_id)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None