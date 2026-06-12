'use client';

import React from 'react';
import { Clock } from 'lucide-react';
import { Email } from '../types';

interface ThreadViewerProps {
  emails: Email[];
  subject: string;
}

export default function ThreadViewer({ emails, subject }: ThreadViewerProps) {
  
  // Highlight entity matches (money, BTC, JIRA ticket numbers, orders, email handles)
  const highlightEntities = (text: string) => {
    if (!text) return '';
    
    const regex = /(\$[0-9,]+(?:\.[0-9]{2})?|[0-9.]+\s*BTC|SEN-[0-9]+-[0-9]+|Order\s*#[0-9]+|[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})/gi;
    const parts = text.split(regex);
    
    return parts.map((part, index) => {
      if (part.match(regex)) {
        let style = 'underline decoration-2 decoration-indigo-500 text-indigo-700 font-bold px-0.5 rounded bg-indigo-50';
        
        if (part.startsWith('$') || part.toLowerCase().includes('btc')) {
          style = 'underline decoration-2 decoration-emerald-500 text-emerald-700 font-bold px-0.5 rounded bg-emerald-50';
        } else if (part.toUpperCase().startsWith('SEN-') || part.toLowerCase().includes('order')) {
          style = 'underline decoration-2 decoration-purple-500 text-purple-700 font-bold px-0.5 rounded bg-purple-50';
        }
        return (
          <span key={index} className={style}>
            {part}
          </span>
        );
      }
      return part;
    });
  };

  return (
    <div className="flex flex-col gap-4 flex-1 min-h-0 overflow-y-auto pr-2 custom-scrollbar">
      <div className="border-b border-slate-100 pb-2 mb-2">
        <h2 className="text-base font-extrabold text-slate-800">{subject}</h2>
        <p className="text-[10px] text-slate-400 font-medium">
          Conversation Thread History ({emails.length} message{emails.length !== 1 ? 's' : ''})
        </p>
      </div>

      {emails.map((email) => {
        const dateStr = new Date(email.timestamp).toLocaleString();
        
        return (
          <div key={email.id} className="bg-white border border-slate-200 rounded-xl p-4 flex flex-col gap-2 shadow-sm">
            <div className="flex items-center justify-between border-b border-slate-100 pb-2 gap-2">
              <div className="flex items-center gap-2">
                <div className="h-7 w-7 rounded-full bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold text-xs">
                  {email.sender.charAt(0).toUpperCase()}
                </div>
                <div className="flex flex-col">
                  <span className="text-xs font-bold text-slate-700">{email.sender}</span>
                  <span className="text-[10px] text-slate-400 font-semibold">To: SenAI Support</span>
                </div>
              </div>

              <div className="flex items-center gap-1.5 text-slate-400">
                <Clock className="h-3 w-3" />
                <span className="text-[10px] font-semibold">{dateStr}</span>
              </div>
            </div>

            {/* Email Body with High-Contrast Entity Highlights */}
            <div className="text-xs text-slate-600 whitespace-pre-wrap leading-relaxed font-medium">
              {highlightEntities(email.body)}
            </div>
          </div>
        );
      })}
    </div>
  );
}
