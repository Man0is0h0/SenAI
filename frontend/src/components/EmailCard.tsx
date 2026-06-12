'use client';

import { Thread } from '../types';

interface EmailCardProps {
  thread: Thread;
  isSelected: boolean;
  onClick: () => void;
}

export default function EmailCard({ thread, isSelected, onClick }: EmailCardProps) {
  const lastEmail = thread.last_email;
  
  // Format Date
  const dateStr = lastEmail?.timestamp
    ? new Date(lastEmail.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    : '';

  // Sentiment Color Styles
  const getSentimentStyles = (sentiment?: string) => {
    switch (sentiment) {
      case 'Positive':
        return 'bg-green-50 text-green-700 border-green-200';
      case 'Negative':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'Mixed':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      default:
        return 'bg-slate-50 text-slate-600 border-slate-200';
    }
  };

  // Urgency Color Styles
  const getUrgencyStyles = (urgency?: string) => {
    switch (urgency) {
      case 'Critical':
        return 'bg-red-50 text-red-700 border-red-200 font-extrabold';
      case 'High':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'Medium':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      default:
        return 'bg-slate-50 text-slate-600 border-slate-200';
    }
  };

  // Category Colors
  const getCategoryStyles = (category?: string) => {
    switch (category) {
      case 'Legal':
        return 'bg-purple-50 text-purple-700 border-purple-200';
      case 'Security':
        return 'bg-red-50 text-red-700 border-red-200';
      case 'Compliance':
        return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'Billing':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'Spam':
        return 'bg-slate-100 text-slate-700 border-slate-200';
      default:
        return 'bg-indigo-50 text-indigo-700 border-indigo-200';
    }
  };

  return (
    <button
      onClick={onClick}
      type="button"
      className={`w-full text-left p-3 rounded-xl border transition-all duration-200 focus:outline-none ${
        isSelected
          ? 'bg-slate-50 border-indigo-500 shadow-sm'
          : 'bg-white border-slate-200 hover:bg-slate-50/50'
      }`}
    >
      <div className="flex items-center justify-between gap-2 mb-1">
        <span className="text-xs font-bold text-indigo-600 truncate max-w-[150px]">
          {thread.contact?.company || thread.sender_email.split('@')[0]}
        </span>
        <span className="text-[10px] text-slate-400 font-semibold">{dateStr}</span>
      </div>

      <h3 className="text-xs font-bold text-slate-800 truncate mb-1">
        {thread.subject || 'No Subject'}
      </h3>

      <p className="text-[11px] text-slate-500 line-clamp-2 mb-2 leading-relaxed font-medium">
        {lastEmail?.body || 'No message content.'}
      </p>

      <div className="flex flex-wrap gap-1.5">
        {/* Sentiment Badge */}
        {lastEmail?.category && lastEmail.category !== 'Spam' && (
          <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ${getSentimentStyles(lastEmail?.sentiment_score !== undefined ? (lastEmail.sentiment_score > 0.1 ? 'Positive' : lastEmail.sentiment_score < -0.1 ? 'Negative' : 'Neutral') : undefined)}`}>
            {lastEmail?.sentiment_score !== undefined ? (lastEmail.sentiment_score > 0.1 ? 'Positive' : lastEmail.sentiment_score < -0.1 ? 'Negative' : 'Neutral') : 'Neutral'}
          </span>
        )}

        {/* Category Badge */}
        {lastEmail?.category && (
          <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ${getCategoryStyles(lastEmail.category)}`}>
            {lastEmail.category}
          </span>
        )}

        {/* Urgency Badge */}
        {lastEmail?.urgency && (
          <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ${getUrgencyStyles(lastEmail.urgency)}`}>
            {lastEmail.urgency}
          </span>
        )}
        
        {/* Status indicator */}
        <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ml-auto ${
          thread.status === 'Resolved'
            ? 'bg-green-50 text-green-700 border-green-200'
            : thread.status === 'Escalated'
            ? 'bg-rose-50 text-rose-700 border-rose-200'
            : 'bg-indigo-50 text-indigo-700 border-indigo-200'
        }`}>
          {thread.status}
        </span>
      </div>
    </button>
  );
}
