'use client';

import React from 'react';
import { Database, FileText } from 'lucide-react';
import { RagChunk } from '../types';

interface RagEvidencePanelProps {
  chunks?: RagChunk[];
}

export default function RagEvidencePanel({ chunks = [] }: RagEvidencePanelProps) {
  
  if (!chunks || chunks.length === 0) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
        <div className="flex items-center gap-2 mb-2">
          <Database className="h-4 w-4 text-indigo-600" />
          <h2 className="text-sm font-bold text-slate-800 tracking-wide uppercase">RAG Grounding Evidence</h2>
        </div>
        <p className="text-xs text-slate-400 text-center py-4">
          No active RAG grounding context loaded. Select a thread.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-col gap-3 shadow-sm">
      <div className="flex items-center gap-2">
        <Database className="h-4 w-4 text-indigo-600" />
        <h2 className="text-sm font-bold text-slate-800 tracking-wide uppercase">RAG Grounding Evidence</h2>
        <span className="text-[10px] text-green-700 font-bold bg-green-50 border border-green-200 px-2 py-0.5 rounded-full ml-auto">
          Grounded Response
        </span>
      </div>

      <div className="flex flex-col gap-3 max-h-[250px] overflow-y-auto pr-1 custom-scrollbar">
        {chunks.map((chunk, index) => {
          const score = chunk.similarity_score !== undefined ? Math.round(chunk.similarity_score * 100) : 90;
          
          return (
            <div key={index} className="bg-slate-50 border border-slate-200 rounded-lg p-3 flex flex-col gap-1.5">
              <div className="flex items-center justify-between border-b border-slate-100 pb-1 gap-2">
                <div className="flex items-center gap-1.5 text-indigo-700 font-bold text-[11px] truncate">
                  <FileText className="h-3.5 w-3.5 text-indigo-600" />
                  <span>[{chunk.source}]</span>
                  {chunk.section && (
                    <span className="text-slate-500 font-medium text-[10px] truncate">({chunk.section})</span>
                  )}
                </div>
                
                {/* Similarity Score */}
                <span className={`text-[10px] font-black px-1.5 py-0.5 rounded border shrink-0 ${
                  score >= 85 ? 'bg-green-50 text-green-700 border-green-200' : 'bg-amber-50 text-amber-700 border-amber-200'
                }`}>
                  Score: 0.{score}
                </span>
              </div>

              {/* Fragment content */}
              <p className="text-[11px] text-slate-600 italic leading-relaxed whitespace-pre-wrap font-medium">
                "{chunk.chunk_text}"
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
