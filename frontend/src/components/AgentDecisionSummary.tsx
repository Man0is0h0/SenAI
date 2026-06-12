'use client';

import React from 'react';
import { Sparkles, HelpCircle, CheckCircle, AlertTriangle } from 'lucide-react';

interface AgentDecisionSummaryProps {
  category?: string;
  urgency?: string;
  confidence?: number;
  requiresHuman: boolean;
  finalAction?: string;
}

export default function AgentDecisionSummary({
  category = 'Inquiry',
  urgency = 'Medium',
  confidence = 1.0,
  requiresHuman,
  finalAction = 'None'
}: AgentDecisionSummaryProps) {
  
  // Category Color Badge
  const getCategoryColor = (cat: string) => {
    switch (cat) {
      case 'Legal': return 'bg-purple-50 text-purple-700 border-purple-200';
      case 'Security': return 'bg-red-50 text-red-700 border-red-200';
      case 'Compliance': return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'Billing': return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'Spam': return 'bg-slate-100 text-slate-700 border-slate-200';
      default: return 'bg-indigo-50 text-indigo-700 border-indigo-200';
    }
  };

  // Urgency Color Badge
  const getUrgencyColor = (urg: string) => {
    switch (urg) {
      case 'Critical': return 'bg-red-50 text-red-700 border-red-200 font-extrabold';
      case 'High': return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'Medium': return 'bg-amber-50 text-amber-700 border-amber-200';
      default: return 'bg-slate-50 text-slate-600 border-slate-200';
    }
  };

  // Human Review Badge
  const getReviewStatus = () => {
    if (requiresHuman) {
      return {
        label: 'Required',
        color: 'bg-rose-50 text-rose-700 border-rose-200',
        icon: <AlertTriangle className="h-3.5 w-3.5 text-rose-600 shrink-0" />
      };
    }
    return {
      label: 'Approved (Auto)',
      color: 'bg-green-50 text-green-700 border-green-200',
      icon: <CheckCircle className="h-3.5 w-3.5 text-green-600 shrink-0" />
    };
  };

  const reviewState = getReviewStatus();

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
      <div className="flex items-center gap-2 mb-3">
        <Sparkles className="h-4 w-4 text-indigo-600" />
        <h2 className="text-sm font-bold text-slate-800 tracking-wide uppercase">Agent Decision Summary</h2>
      </div>

      <div className="grid grid-cols-2 gap-3 mb-2">
        {/* Category */}
        <div className="flex flex-col gap-1 bg-slate-50 border border-slate-100 p-2.5 rounded-lg">
          <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Classification</span>
          <span className={`px-2 py-0.5 rounded text-xs font-bold border w-fit ${getCategoryColor(category)}`}>
            {category}
          </span>
        </div>

        {/* Urgency */}
        <div className="flex flex-col gap-1 bg-slate-50 border border-slate-100 p-2.5 rounded-lg">
          <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Urgency Triage</span>
          <span className={`px-2 py-0.5 rounded text-xs font-bold border w-fit ${getUrgencyColor(urgency)}`}>
            {urgency}
          </span>
        </div>

        {/* Confidence */}
        <div className="flex flex-col gap-1 bg-slate-50 border border-slate-100 p-2.5 rounded-lg">
          <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">LLM Confidence</span>
          <span className="text-xs font-black text-slate-800 px-2 py-0.5">
            {Math.round(confidence * 100)}%
          </span>
        </div>

        {/* Human Review Status */}
        <div className="flex flex-col gap-1 bg-slate-50 border border-slate-100 p-2.5 rounded-lg">
          <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Human Review</span>
          <div className={`flex items-center gap-1.5 px-2 py-0.5 rounded text-xs font-bold border w-fit ${reviewState.color}`}>
            {reviewState.icon}
            <span>{reviewState.label}</span>
          </div>
        </div>
      </div>

      {/* Final Action Summary */}
      <div className="flex items-center justify-between bg-slate-50 border border-slate-200 p-3 rounded-lg mt-3">
        <span className="text-xs text-slate-600 font-bold">Orchestrator Verdict:</span>
        <span className={`px-3 py-1 rounded-full text-xs font-extrabold border ${
          finalAction === 'Escalate'
            ? 'bg-rose-50 text-rose-700 border-rose-200'
            : finalAction === 'Auto-Reply'
            ? 'bg-green-50 text-green-700 border-green-200'
            : 'bg-slate-100 text-slate-600 border-slate-200'
        }`}>
          {finalAction}
        </span>
      </div>
    </div>
  );
}
