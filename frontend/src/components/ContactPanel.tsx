'use client';

import React, { useState, useEffect } from 'react';
import { User, ShieldAlert, Award, FileText, Send, XOctagon } from 'lucide-react';
import { Contact } from '../types';

interface ContactPanelProps {
  contact?: Contact;
  proposedDraft?: string;
  onApprove: (draft: string) => void;
  onEscalate: () => void;
  onSpam: () => void;
  isActionPending: boolean;
}

export default function ContactPanel({
  contact,
  proposedDraft = '',
  onApprove,
  onEscalate,
  onSpam,
  isActionPending
}: ContactPanelProps) {
  const [draft, setDraft] = useState(proposedDraft);

  useEffect(() => {
    setDraft(proposedDraft);
  }, [proposedDraft]);

  if (!contact) {
    return (
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-center text-xs text-slate-400">
        No contact selected.
      </div>
    );
  }

  const churnRisk = contact.churn_risk_score || 0.0;
  
  // Risk colors
  const getChurnRiskColor = (score: number) => {
    if (score >= 0.6) return 'bg-red-500';
    if (score >= 0.4) return 'bg-amber-500';
    return 'bg-green-500';
  };

  const getChurnText = (score: number) => {
    if (score >= 0.6) return 'Critical Risk';
    if (score >= 0.4) return 'Moderate Alert';
    return 'Low / Stable';
  };

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-col gap-4 shadow-sm">
      {/* Contact Profile */}
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-indigo-50 text-indigo-600 border border-indigo-100 flex items-center justify-center font-bold">
            <User className="h-5 w-5" />
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-bold text-slate-800 leading-snug">{contact.name}</span>
            <span className="text-xs text-slate-500 font-semibold">{contact.company || 'Private Domain'}</span>
          </div>
        </div>

        {/* VIP Status Badge */}
        {contact.status === 'VIP' && (
          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-black tracking-wider bg-yellow-50 text-yellow-700 border border-yellow-200 uppercase">
            <Award className="h-3 w-3" />
            <span>VIP Client</span>
          </span>
        )}
      </div>

      <div className="border-t border-slate-100 pt-3 flex flex-col gap-3">
        {/* Account Value */}
        <div className="flex justify-between items-center text-xs">
          <span className="text-slate-500 font-semibold">Account Value</span>
          <span className="text-slate-800 font-extrabold">${contact.account_value?.toLocaleString()}</span>
        </div>

        {/* Churn Risk Score progress bar */}
        <div className="flex flex-col gap-1.5">
          <div className="flex justify-between items-center text-xs">
            <span className="text-slate-500 font-semibold">Churn Risk Probability</span>
            <span className={`text-[10px] font-black px-1.5 py-0.5 rounded border uppercase ${
              churnRisk >= 0.6
                ? 'bg-red-50 text-red-700 border-red-200'
                : churnRisk >= 0.4
                ? 'bg-amber-50 text-amber-700 border-amber-200'
                : 'bg-green-50 text-green-700 border-green-200'
            }`}>
              {getChurnText(churnRisk)} ({Math.round(churnRisk * 100)}%)
            </span>
          </div>
          <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden border border-slate-200">
            <div
              className={`h-full rounded-full transition-all duration-500 ${getChurnRiskColor(churnRisk)}`}
              style={{ width: `${churnRisk * 100}%` }}
            />
          </div>
        </div>
      </div>

      {/* Proposed Reply Content Editor */}
      <div className="border-t border-slate-100 pt-3 flex flex-col gap-2">
        <div className="flex items-center gap-1.5">
          <FileText className="h-3.5 w-3.5 text-indigo-600" />
          <span className="text-xs font-bold text-slate-700">Proposed Response Draft</span>
        </div>

        {proposedDraft ? (
          <textarea
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            className="w-full h-[120px] bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-xs text-slate-800 font-medium focus:outline-none focus:border-indigo-500 custom-scrollbar leading-relaxed resize-none"
            placeholder="Reviewer can modify proposed AI draft..."
          />
        ) : (
          <div className="w-full h-[60px] bg-slate-50 border border-slate-200 border-dashed rounded-lg flex items-center justify-center text-[10px] text-slate-400 font-medium">
            Draft response withheld or not generated (e.g. security block).
          </div>
        )}
      </div>

      {/* Action Buttons */}
      <div className="grid grid-cols-2 gap-2 mt-2">
        {proposedDraft && (
          <button
            onClick={() => onApprove(draft)}
            disabled={isActionPending}
            className="flex items-center justify-center gap-1.5 bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-3 rounded-lg text-xs transition duration-200 disabled:opacity-40 disabled:pointer-events-none cursor-pointer"
          >
            <Send className="h-3.5 w-3.5" />
            <span>Approve & Send</span>
          </button>
        )}

        <button
          onClick={onEscalate}
          disabled={isActionPending}
          className={`flex items-center justify-center gap-1.5 bg-rose-50 border border-rose-200 hover:bg-rose-600 hover:text-white text-rose-700 font-bold py-2 px-3 rounded-lg text-xs transition duration-200 disabled:opacity-40 disabled:pointer-events-none cursor-pointer ${
            !proposedDraft ? 'col-span-2' : ''
          }`}
        >
          <ShieldAlert className="h-3.5 w-3.5" />
          <span>Escalate Review</span>
        </button>

        {proposedDraft && (
          <button
            onClick={onSpam}
            disabled={isActionPending}
            className="flex items-center justify-center gap-1.5 bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-600 hover:text-slate-800 font-semibold py-2 px-3 rounded-lg text-xs transition duration-200 disabled:opacity-40 col-span-2 cursor-pointer"
          >
            <XOctagon className="h-3.5 w-3.5" />
            <span>Mark as Spam</span>
          </button>
        )}
      </div>
    </div>
  );
}
