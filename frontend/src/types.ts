export interface GraphNode {
  id: string;
  name: string;
  type: string;
  file_path: string;
  metadata?: Record<string, any>;
}

export interface GraphEdge {
  source: string;
  target: string;
  relation: string;
}

export interface RepositoryGraph {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface IngestionResult {
  project_name?: string;
  primary_language?: string;
  total_files: number;
  total_lines?: number;
  files?: Array<{
    relative_path: string;
    language: string;
    line_count: number;
    size_bytes: number;
  }>;
  graph?: RepositoryGraph;
}
