import React, { useMemo } from "react";
import ForceGraph2D from "react-force-graph-2d";

export function CodeGraph({ graphData }) {
  // Safely process nodes and links with fallback defaults
  const formattedData = useMemo(() => {
    if (!graphData) return { nodes: [], links: [] };

    // Safety checks with optional chaining and empty arrays
    const nodes = (graphData.nodes || []).map((node) => ({
      id: node.id,
      name: node.name || node.id,
      val: node.type === "file" ? 4 : node.type === "class" ? 2 : 1,
      color:
        node.type === "file"
          ? "#60a5fa"
          : node.type === "class"
            ? "#34d399"
            : "#fbbf24",
      ...node,
    }));

    const links = (graphData.links || []).map((link) => ({
      source: link.source,
      target: link.target,
      label: link.relation || "",
      ...link,
    }));

    return { nodes, links };
  }, [graphData]);

  // Loading or Empty State Guard
  if (
    !graphData ||
    (!formattedData.nodes.length && !formattedData.links.length)
  ) {
    return (
      <div className="flex items-center justify-center h-full w-full bg-slate-900 text-slate-400 p-8 rounded-lg border border-slate-800">
        <p className="text-sm font-medium">
          No graph data loaded. Upload a repository or select a project to
          visualize dependencies.
        </p>
      </div>
    );
  }

  return (
    <div className="w-full h-full min-h-[400px] bg-slate-900 rounded-lg overflow-hidden border border-slate-800">
      <ForceGraph2D
        graphData={formattedData}
        nodeLabel={(node) =>
          `${node.type?.toUpperCase()}: ${node.name || node.id}`
        }
        nodeAutoColorBy="type"
        linkDirectionalArrowLength={3.5}
        linkDirectionalArrowRelPos={1}
        linkCurvature={0.25}
      />
    </div>
  );
}

export default CodeGraph;
