import { useState } from "react";
import { FileUpload } from "./components/FileUpload";
import CodeGraph from "./components/CodeGraph";
import type { IngestionResult } from "./types";

function App() {
  const [ingestionData, setIngestionData] = useState<IngestionResult | null>(
    null,
  );

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-8 font-sans">
      <header className="max-w-6xl mx-auto mb-8 flex justify-between items-center border-b border-slate-800 pb-4">
        <div>
          <h1 className="text-3xl font-extrabold text-indigo-400 tracking-tight">
            🔮 CodeOracle
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Legacy Code Intelligence & Modernization Platform
          </p>
        </div>
        {ingestionData && (
          <button
            onClick={() => setIngestionData(null)}
            className="px-4 py-2 text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-md transition"
          >
            Upload New Project
          </button>
        )}
      </header>

      <main className="max-w-6xl mx-auto space-y-8">
        {!ingestionData ? (
          <FileUpload onIngestSuccess={(data) => setIngestionData(data)} />
        ) : (
          <div className="space-y-8">
            {/* Project Summary Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl">
                <span className="text-slate-400 text-xs font-medium uppercase">
                  Project Name
                </span>
                <p className="text-lg font-bold text-slate-200 mt-1 truncate">
                  {ingestionData.project_name || "Uploaded Project"}
                </p>
              </div>
              <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl">
                <span className="text-slate-400 text-xs font-medium uppercase">
                  Primary Language
                </span>
                <p className="text-lg font-bold text-indigo-400 mt-1 capitalize">
                  {ingestionData.primary_language || "python"}
                </p>
              </div>
              <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl">
                <span className="text-slate-400 text-xs font-medium uppercase">
                  Total Files
                </span>
                <p className="text-lg font-bold text-slate-200 mt-1">
                  {ingestionData.total_files}
                </p>
              </div>
              <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl">
                <span className="text-slate-400 text-xs font-medium uppercase">
                  Total Lines of Code
                </span>
                <p className="text-lg font-bold text-slate-200 mt-1">
                  {(ingestionData.total_lines ?? 0).toLocaleString()}
                </p>
              </div>
            </div>

            {/* Architecture Graph Section */}
            {ingestionData.graph && (
              <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg space-y-4">
                <div className="flex justify-between items-center">
                  <h2 className="text-xl font-bold text-slate-200">
                    Repository Architecture Graph
                  </h2>
                  <div className="flex items-center gap-4 text-xs text-slate-400">
                    <span className="flex items-center gap-1">
                      <span className="w-2.5 h-2.5 rounded-full bg-blue-500 inline-block"></span>{" "}
                      Files
                    </span>
                    <span className="flex items-center gap-1">
                      <span className="w-2.5 h-2.5 rounded-full bg-purple-500 inline-block"></span>{" "}
                      Classes
                    </span>
                    <span className="flex items-center gap-1">
                      <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block"></span>{" "}
                      Functions / Methods
                    </span>
                  </div>
                </div>
                <CodeGraph graphData={ingestionData.graph} />
              </div>
            )}

            {/* File Manifest Table */}
            {ingestionData.files && (
              <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
                <div className="px-6 py-4 border-b border-slate-800 font-semibold text-slate-300">
                  File Manifest
                </div>
                <div className="max-h-96 overflow-y-auto">
                  <table className="w-full text-left text-sm text-slate-400">
                    <thead className="bg-slate-950 text-slate-500 text-xs uppercase sticky top-0">
                      <tr>
                        <th className="px-6 py-3">File Path</th>
                        <th className="px-6 py-3">Language</th>
                        <th className="px-6 py-3">Lines</th>
                        <th className="px-6 py-3">Size</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/50">
                      {ingestionData.files.map((file, idx) => (
                        <tr key={idx} className="hover:bg-slate-800/40">
                          <td className="px-6 py-3 font-mono text-xs text-slate-200">
                            {file.relative_path}
                          </td>
                          <td className="px-6 py-3">
                            <span
                              className={`px-2 py-0.5 rounded text-xs font-medium ${
                                file.language === "python"
                                  ? "bg-blue-950 text-blue-300 border border-blue-800"
                                  : file.language === "java"
                                    ? "bg-amber-950 text-amber-300 border border-amber-800"
                                    : "bg-slate-800 text-slate-400"
                              }`}
                            >
                              {file.language}
                            </span>
                          </td>
                          <td className="px-6 py-3">{file.line_count}</td>
                          <td className="px-6 py-3">
                            {(file.size_bytes / 1024).toFixed(1)} KB
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
