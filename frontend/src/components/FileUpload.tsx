import React, { useState } from "react";
import type { IngestionResult } from "../types";

interface FileUploadProps {
  onIngestSuccess: (data: IngestionResult) => void;
}

export const FileUpload: React.FC<FileUploadProps> = ({ onIngestSuccess }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (!selectedFile) return;

    if (!selectedFile.name.endsWith(".zip")) {
      setError("Please select a valid .zip archive.");
      return;
    }

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await fetch(
        "http://localhost:8000/api/v1/ingest/upload",
        {
          method: "POST",
          body: formData,
        },
      );

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || "Failed to upload codebase");
      }

      const data: IngestionResult = await response.json();
      onIngestSuccess(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto p-6 bg-slate-900 text-white rounded-xl border border-slate-800 shadow-xl">
      <h2 className="text-xl font-bold mb-4 text-indigo-400">
        Upload Legacy Codebase
      </h2>

      <label className="flex flex-col items-center justify-center w-full h-44 border-2 border-dashed border-slate-700 hover:border-indigo-500 rounded-lg cursor-pointer bg-slate-950 transition-colors">
        <div className="flex flex-col items-center justify-center pt-5 pb-6">
          <svg
            className="w-10 h-10 mb-3 text-slate-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth="2"
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
          <p className="mb-2 text-sm text-slate-300 font-semibold">
            Click to upload or drag & drop
          </p>
          <p className="text-xs text-slate-500">
            ZIP archives containing Python or Java projects (max 50MB)
          </p>
        </div>
        <input
          type="file"
          accept=".zip"
          className="hidden"
          onChange={handleFileChange}
          disabled={loading}
        />
      </label>

      {loading && (
        <div className="mt-4 text-center text-indigo-400 animate-pulse font-medium">
          Extracting and analyzing codebase structure...
        </div>
      )}

      {error && (
        <div className="mt-4 p-3 bg-red-950/80 border border-red-800 text-red-300 rounded-md text-sm">
          {error}
        </div>
      )}
    </div>
  );
};
