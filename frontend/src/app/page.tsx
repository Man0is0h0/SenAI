'use client';

import React, { useState, useEffect } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import {
  useThreadsQuery,
  useThreadDetailsQuery,
  useRunAgentMutation
} from '../hooks/useCrmApi';
import { Thread } from '../types';
import ScenarioReplayPanel from '../components/ScenarioReplayPanel';
import EmailCard from '../components/EmailCard';
import ThreadViewer from '../components/ThreadViewer';
import AgentTrace from '../components/AgentTrace';
import AgentDecisionSummary from '../components/AgentDecisionSummary';
import ContactPanel from '../components/ContactPanel';
import RagEvidencePanel from '../components/RagEvidencePanel';
import LiveEventStream, { StreamEvent } from '../components/LiveEventStream';
import { Search, ChevronLeft, ChevronRight, Inbox, MessageSquare } from 'lucide-react';
import { useDemo } from '../context/DemoContext';

export default function MissionControlInbox() {
  const { isDemoMode, lastWsEvent } = useDemo();
  const queryClient = useQueryClient();

  // Search & Filter State
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('');
  const [urgency, setUrgency] = useState('');
  const [sentiment, setSentiment] = useState('');
  const [statusTab, setStatusTab] = useState('All'); // All | Needs Human | Auto-Replied | Escalated | Spam
  const [page, setPage] = useState(1);
  const limit = 6;

  // Selected thread tracking
  const [selectedSender, setSelectedSender] = useState<string | null>(null);
  const [selectedThreadId, setSelectedThreadId] = useState<string | null>(null);

  // Live Operations Feed
  const [eventLogs, setEventLogs] = useState<StreamEvent[]>([]);

  // React Query queries
  const { data: threadsData, isPending: isInboxPending } = useThreadsQuery({
    search,
    category,
    urgency,
    sentiment,
    status: statusTab === 'All' ? undefined : statusTab,
    page,
    limit
  });

  const { data: detailsData, isPending: isDetailsPending } = useThreadDetailsQuery(
    selectedSender || undefined
  );

  const runAgentMutation = useRunAgentMutation();

  // Selected active thread/email mappings
  const activeThreadGroup = detailsData?.threads?.find(
    (tg) => tg.thread.thread_id === selectedThreadId
  ) || detailsData?.threads?.[0];

  const activeThread = activeThreadGroup?.thread;
  const emails = activeThreadGroup?.emails || [];
  const ragContext = activeThreadGroup?.rag_context || [];
  const contact = threadsData?.threads?.find((t) => t.sender_email === selectedSender)?.contact;

  // Fetch last email's classification and agent status
  const lastEmail = emails[emails.length - 1];
  const lastEmailId = lastEmail?.id;
  const requiresHuman = lastEmail?.requires_human || false;
  const trace = lastEmail?.reasoning_trace || [];
  const proposedReply = lastEmail?.proposed_reply;
  const finalAction = lastEmail?.final_action;

  // Watch WebSocket event stream pushes
  useEffect(() => {
    if (lastWsEvent) {
      const timeStr = new Date(lastWsEvent.timestamp).toLocaleTimeString();
      let logMsg = '';

      if (lastWsEvent.event_type === 'EmailIngested') {
        logMsg = `Email received from "${lastWsEvent.data.sender}" - "${lastWsEvent.data.subject}"`;
      } else if (lastWsEvent.event_type === 'ClassificationCompleted') {
        logMsg = `Thread [${lastWsEvent.data.thread_id}] classified as "${lastWsEvent.data.category}" (${lastWsEvent.data.urgency})`;
      } else if (lastWsEvent.event_type === 'AgentActionCreated') {
        logMsg = `Agent executed step: ${lastWsEvent.data.action_type}`;
      } else if (lastWsEvent.event_type === 'EscalationTriggered') {
        logMsg = `⚠️ Escalation raised: ${lastWsEvent.data.reason}`;
      } else if (lastWsEvent.event_type === 'ReplyApproved') {
        logMsg = `✅ Auto-response dispatched to ${lastWsEvent.data.email_id}`;
      }

      const newLog: StreamEvent = {
        id: Math.random().toString(),
        time: timeStr,
        type: lastWsEvent.event_type,
        msg: logMsg || JSON.stringify(lastWsEvent.data)
      };

      setEventLogs((prev) => [...prev, newLog].slice(-100)); // Keep last 100 events

      // Force React Query caches update
      queryClient.invalidateQueries({ queryKey: ['threads'] });
      queryClient.invalidateQueries({ queryKey: ['threadDetails'] });
      queryClient.invalidateQueries({ queryKey: ['analytics'] });

      // Auto-select newly ingested thread for demo smoothness
      if (lastWsEvent.event_type === 'EmailIngested' && lastWsEvent.data.sender) {
        setSelectedSender(lastWsEvent.data.sender);
        setSelectedThreadId(lastWsEvent.data.thread_id);
      }
    }
  }, [lastWsEvent, queryClient]);

  // Set first item as default selection when threads finish loading
  useEffect(() => {
    if (threadsData?.threads && threadsData.threads.length > 0 && !selectedSender) {
      const first = threadsData.threads[0];
      setSelectedSender(first.sender_email);
      setSelectedThreadId(first.thread_id);
    }
  }, [threadsData, selectedSender]);

  const handleScenarioTriggered = (emailId: number, senderEmail: string) => {
    setSelectedSender(senderEmail);
    queryClient.invalidateQueries({ queryKey: ['threads'] });
  };

  const handleThreadSelect = (t: Thread) => {
    setSelectedSender(t.sender_email);
    setSelectedThreadId(t.thread_id);
  };

  const triggerAgentRun = async () => {
    if (lastEmailId) {
      try {
        await runAgentMutation.mutateAsync(lastEmailId);
      } catch (err) {
        console.error('Manual agent trigger failed:', err);
      }
    }
  };

  const handleApprove = async (draft: string) => {
    console.log('Approve draft response:', draft);
    alert('Response Draft Sent Successfully!');
    queryClient.invalidateQueries({ queryKey: ['threads'] });
    queryClient.invalidateQueries({ queryKey: ['threadDetails'] });
  };

  const handleEscalate = () => {
    alert('Thread escalated to Senior CRM Supervisor.');
    queryClient.invalidateQueries({ queryKey: ['threads'] });
    queryClient.invalidateQueries({ queryKey: ['threadDetails'] });
  };

  const handleSpam = () => {
    alert('Thread marked as spam and archived.');
    queryClient.invalidateQueries({ queryKey: ['threads'] });
    queryClient.invalidateQueries({ queryKey: ['threadDetails'] });
  };

  const totalPages = threadsData ? Math.ceil(threadsData.total / limit) : 1;

  const tabs = ['All', 'Needs Human', 'Auto-Replied', 'Escalated', 'Spam'];

  return (
    <div className="flex flex-col gap-4 flex-1 min-h-0 lg:h-full lg:overflow-hidden">
      {/* Top Demo Scenario Replay panel */}
      {isDemoMode && (
        <ScenarioReplayPanel onScenarioTriggered={handleScenarioTriggered} />
      )}

      {/* Main Two-Pane Inbox Workspace Layout */}
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:h-full">
        
        {/* Sidebar: Search Filters & Inbox Thread List */}
        <div className="lg:col-span-4 bg-white border border-slate-200 rounded-xl p-4 flex flex-col gap-4 shadow-sm lg:h-full lg:min-h-0">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-extrabold text-slate-800 tracking-wider uppercase flex items-center gap-2">
              <Inbox className="h-4 w-4 text-indigo-600" />
              <span>Triage Inbox</span>
            </h2>
            <span className="text-xs text-slate-400 font-bold">
              {threadsData?.total || 0} threads
            </span>
          </div>

          {/* Search bar */}
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search sender, company, body..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              className="w-full bg-slate-50 border border-slate-200 hover:border-slate-350 focus:border-indigo-500 transition rounded-lg pl-9 pr-4 py-2 text-xs text-slate-800 focus:outline-none placeholder-slate-400 font-medium"
            />
          </div>

          {/* Filters Selectors */}
          <div className="grid grid-cols-3 gap-2">
            <select
              value={category}
              onChange={(e) => {
                setCategory(e.target.value);
                setPage(1);
              }}
              className="bg-slate-50 border border-slate-200 rounded-lg p-2 text-[10px] text-slate-600 font-bold focus:outline-none focus:border-indigo-500"
            >
              <option value="">Category</option>
              <option value="Legal">Legal</option>
              <option value="Security">Security</option>
              <option value="Billing">Billing</option>
              <option value="Compliance">Compliance</option>
              <option value="Inquiry">Inquiry</option>
              <option value="Spam">Spam</option>
            </select>

            <select
              value={urgency}
              onChange={(e) => {
                setUrgency(e.target.value);
                setPage(1);
              }}
              className="bg-slate-50 border border-slate-200 rounded-lg p-2 text-[10px] text-slate-600 font-bold focus:outline-none focus:border-indigo-500"
            >
              <option value="">Urgency</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
            </select>

            <select
              value={sentiment}
              onChange={(e) => {
                setSentiment(e.target.value);
                setPage(1);
              }}
              className="bg-slate-50 border border-slate-200 rounded-lg p-2 text-[10px] text-slate-600 font-bold focus:outline-none focus:border-indigo-500"
            >
              <option value="">Sentiment</option>
              <option value="Positive">Positive</option>
              <option value="Negative">Negative</option>
              <option value="Neutral">Neutral</option>
            </select>
          </div>

          {/* Status Tabs system */}
          <div className="flex border-b border-slate-100 gap-1 overflow-x-auto pb-1 custom-scrollbar select-none">
            {tabs.map((tab) => (
              <button
                key={tab}
                onClick={() => {
                  setStatusTab(tab);
                  setPage(1);
                }}
                className={`text-[10px] font-bold px-2.5 py-1.5 rounded transition shrink-0 ${
                  statusTab === tab
                    ? 'bg-indigo-50 text-indigo-700 border border-indigo-100'
                    : 'text-slate-500 hover:text-slate-800'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>

          {/* Thread list content */}
          <div className="flex-1 min-h-0 overflow-y-auto flex flex-col gap-2 pr-1 custom-scrollbar">
            {isInboxPending ? (
              <div className="text-center py-10 text-xs text-slate-400">Loading inbox...</div>
            ) : !threadsData?.threads || threadsData.threads.length === 0 ? (
              <div className="text-center py-10 text-xs text-slate-400">No matching threads.</div>
            ) : (
              threadsData.threads.map((t) => (
                <EmailCard
                  key={t.thread_id}
                  thread={t}
                  isSelected={selectedThreadId === t.thread_id}
                  onClick={() => handleThreadSelect(t)}
                />
              ))
            )}
          </div>

          {/* Pagination Controls */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between border-t border-slate-100 pt-3">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="flex items-center gap-1 text-[10px] font-bold text-slate-500 hover:text-slate-800 disabled:opacity-40 disabled:pointer-events-none cursor-pointer"
              >
                <ChevronLeft className="h-3.5 w-3.5" />
                <span>Prev</span>
              </button>
              <span className="text-[10px] text-slate-400 font-bold">
                Page {page} of {totalPages}
              </span>
              <button
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
                className="flex items-center gap-1 text-[10px] font-bold text-slate-500 hover:text-slate-800 disabled:opacity-40 disabled:pointer-events-none cursor-pointer"
              >
                <span>Next</span>
                <ChevronRight className="h-3.5 w-3.5" />
              </button>
            </div>
          )}

          {/* Bottom Panel: Live Operations Feed timeline */}
          {isDemoMode && (
            <div className="border-t border-slate-100 pt-3 mt-auto shrink-0">
              <LiveEventStream events={eventLogs} />
            </div>
          )}
        </div>

        {/* Workspace: Combined Conversation View & Context Panels */}
        <div className="lg:col-span-8 flex flex-col lg:h-full lg:min-h-0">
          {!activeThread ? (
            <div className="bg-white border border-slate-200 rounded-xl p-20 text-center text-slate-400 shadow-sm flex flex-col items-center justify-center gap-3 h-full">
              <MessageSquare className="h-8 w-8 text-slate-300" />
              <span className="text-sm font-semibold">Select a thread from the inbox to start triaging.</span>
            </div>
          ) : (
            <div className="flex-1 min-h-0 grid grid-cols-1 md:grid-cols-12 gap-6 lg:h-full">
              
              {/* Workspace Left: Thread conversation history + proposed reply editor */}
              <div className="md:col-span-7 flex flex-col lg:h-full lg:min-h-0 gap-4">
                {/* Conversation History Card */}
                <div className="flex-1 min-h-0 bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col gap-4">
                  {isDetailsPending ? (
                    <div className="text-center py-20 text-xs text-slate-400">Loading thread details...</div>
                  ) : (
                    <ThreadViewer emails={emails} subject={activeThread.subject} />
                  )}

                  {/* Trigger Agent run button */}
                  {!finalAction && (
                    <button
                      onClick={triggerAgentRun}
                      disabled={runAgentMutation.isPending}
                      className="w-full mt-2 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold py-2.5 rounded-lg flex items-center justify-center gap-2 transition duration-200 disabled:opacity-40 cursor-pointer shadow-sm"
                    >
                      <span>🚀 Run Autonomous Agent Loop</span>
                    </button>
                  )}
                </div>

                {/* Collapsible Reasoning Trace timeline directly under conversation */}
                <div className="shrink-0">
                  <AgentTrace
                    trace={trace}
                    isPending={runAgentMutation.isPending}
                  />
                </div>
              </div>

              {/* Workspace Right: Customer CRM Panel, Verdict, RAG grounding */}
              <div className="md:col-span-5 flex flex-col lg:h-full lg:min-h-0 gap-4 lg:overflow-y-auto pr-2 custom-scrollbar">
                {/* Agent Decision Summary Card */}
                <AgentDecisionSummary
                  category={lastEmail?.category}
                  urgency={lastEmail?.urgency}
                  confidence={lastEmail?.confidence}
                  requiresHuman={requiresHuman}
                  finalAction={finalAction}
                />

                {/* CRM Customer Profile & Response Action Box */}
                <ContactPanel
                  contact={contact}
                  proposedDraft={proposedReply || undefined}
                  onApprove={handleApprove}
                  onEscalate={handleEscalate}
                  onSpam={handleSpam}
                  isActionPending={runAgentMutation.isPending}
                />

                {/* RAG Grounding Citations */}
                <RagEvidencePanel chunks={ragContext} />
              </div>

            </div>
          )}
        </div>

      </div>
    </div>
  );
}
