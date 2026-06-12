'use client';

import React, { useEffect, useRef } from 'react';
import { Terminal } from 'lucide-react';

export interface StreamEvent {
  time: string;
  type: string;
  msg: string;
  id: string;
}

interface LiveEventStreamProps {
  events: StreamEvent[];
}

export default function LiveEventStream({ events = [] }: LiveEventStreamProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom of events feed
  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [events]);

  const getEventBadgeColor = (type: string) => {
    switch (type) {
      case 'EmailIngested':
        return 'text-cyan-700 bg-cyan-50 border-cyan-200';
      case 'ClassificationCompleted':
        return 'text-indigo-700 bg-indigo-50 border-indigo-200';
      case 'AgentActionCreated':
        return 'text-amber-700 bg-amber-50 border-amber-200';
      case 'EscalationTriggered':
        return 'text-rose-700 bg-rose-50 border-rose-200 animate-pulse';
      case 'ReplyApproved':
        return 'text-green-700 bg-green-50 border-green-200';
      default:
        return 'text-slate-600 bg-slate-100 border-slate-200';
    }
  };

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-2.5 flex flex-col gap-1.5 h-[95px] shadow-sm">
      <div className="flex items-center gap-1.5 border-b border-slate-100 pb-1 select-none">
        <Terminal className="h-3.5 w-3.5 text-indigo-600" />
        <span className="text-[10px] font-bold text-slate-700 uppercase tracking-widest flex items-center gap-1.5">
          <span>Live Operations Feed</span>
          <span className="h-1.5 w-1.5 rounded-full bg-red-500 animate-ping" />
        </span>
      </div>

      <div
        ref={containerRef}
        className="flex flex-col gap-1.5 overflow-y-auto custom-scrollbar flex-1 font-mono text-[10px] leading-relaxed pr-1"
      >
        {events.length === 0 ? (
          <div className="text-slate-400 text-center py-2 italic font-sans select-none">
            No live events received yet. Click a scenario to start.
          </div>
        ) : (
          events.map((ev) => (
            <div key={ev.id} className="flex items-center gap-2 text-slate-600 py-0.5 border-b border-slate-50 last:border-0 hover:bg-slate-50/50 transition-colors rounded px-1">
              <span className="text-slate-400 font-semibold select-none">[{ev.time}]</span>
              <span className={`px-1.5 py-0.5 rounded border text-[9px] font-bold leading-none select-none uppercase shrink-0 ${getEventBadgeColor(ev.type)}`}>
                {ev.type}
              </span>
              <span className="text-slate-700 truncate font-medium">{ev.msg}</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
