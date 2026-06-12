'use client';

import React, { useState } from 'react';
import { Bot, ChevronDown, ChevronUp, Terminal } from 'lucide-react';

interface TraceStep {
  step: number;
  thought: string;
  action: string;
  observation: string;
}

interface AgentTraceProps {
  trace: TraceStep[];
  isPending: boolean;
}

export default function AgentTrace({ trace, isPending }: AgentTraceProps) {
  const [isOpen, setIsOpen] = useState(true);

  if (isPending) {
    return (
      <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-4 flex flex-col items-center justify-center min-h-[150px]">
        <Bot className="h-8 w-8 text-indigo-600 animate-bounce mb-2" />
        <span className="text-xs text-indigo-700 font-bold">Agent is reasoning (ReAct Loop)...</span>
      </div>
    );
  }

  if (!trace || trace.length === 0) {
    return (
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-center text-xs text-slate-400 flex flex-col items-center gap-2">
        <Bot className="h-6 w-6 text-slate-400" />
        <span>No active agent trace. Inject or run a scenario to trigger.</span>
      </div>
    );
  }

  return (
    <div className="bg-white border border-slate-200 rounded-xl overflow-hidden shadow-sm">
      <button
        onClick={() => setIsOpen(!isOpen)}
        type="button"
        className="w-full flex items-center justify-between p-4 bg-slate-50 border-b border-slate-200 text-left font-bold text-xs tracking-wider text-slate-700 uppercase hover:bg-slate-100 transition focus:outline-none"
      >
        <div className="flex items-center gap-2">
          <Bot className="h-4 w-4 text-indigo-600" />
          <span>Agent Autonomous Reasoning Trace</span>
        </div>
        {isOpen ? <ChevronUp className="h-4 w-4 text-slate-500" /> : <ChevronDown className="h-4 w-4 text-slate-500" />}
      </button>

      {isOpen && (
        <div className="p-4 flex flex-col gap-4 max-h-[300px] overflow-y-auto custom-scrollbar">
          {trace.map((step) => (
            <div key={step.step} className="flex gap-3 relative">
              {/* Connector line for stepper */}
              {step.step < trace.length && (
                <div className="absolute left-3.5 top-7 bottom-0 w-0.5 bg-slate-255 bg-slate-200" />
              )}

              {/* Number circle */}
              <div className="h-7 w-7 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-100 flex items-center justify-center font-black text-xs shrink-0">
                {step.step}
              </div>

              {/* Step content */}
              <div className="flex flex-col gap-1.5 w-full bg-slate-50 border border-slate-200 rounded-lg p-3">
                {/* Thought */}
                <div className="text-xs text-slate-800 leading-relaxed font-semibold">
                  <span className="font-extrabold text-indigo-700">Thought: </span>
                  {step.thought}
                </div>

                {/* Action */}
                <div className="text-xs text-slate-600 flex items-center gap-1.5 bg-indigo-50/50 border border-indigo-100 px-2 py-1 rounded font-medium">
                  <Terminal className="h-3 w-3 text-indigo-600 shrink-0" />
                  <span>
                    <span className="font-extrabold text-indigo-700">Action: </span>
                    <code className="text-[11px] font-mono">{step.action}</code>
                  </span>
                </div>

                {/* Observation */}
                <div className="text-xs text-slate-600 bg-amber-50/20 border border-amber-100 px-2 py-1 rounded font-medium">
                  <span className="font-extrabold text-amber-700">Observation: </span>
                  {step.observation}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
