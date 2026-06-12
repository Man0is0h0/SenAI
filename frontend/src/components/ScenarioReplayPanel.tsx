'use client';

import { Play, RotateCcw } from 'lucide-react';
import { useReplayScenarioMutation } from '../hooks/useCrmApi';

interface ScenarioReplayPanelProps {
  onScenarioTriggered: (emailId: number, senderEmail: string) => void;
}

export default function ScenarioReplayPanel({ onScenarioTriggered }: ScenarioReplayPanelProps) {
  const replayMutation = useReplayScenarioMutation();

  const scenarios = [
    {
      name: 'alice',
      label: 'Alice Pricing Inquiry',
      desc: 'Pricing tier negotiation & pro-rata billing checks',
      color: 'border-slate-200 hover:border-cyan-500 hover:bg-cyan-50/20',
      iconColor: 'text-cyan-600',
      sender: 'alice.smith@greenlight-npo.org'
    },
    {
      name: 'bob',
      label: 'Bob SLA Escalation',
      desc: 'P0 outage response SLA credits & legal dispute',
      color: 'border-slate-200 hover:border-amber-500 hover:bg-amber-50/20',
      iconColor: 'text-amber-600',
      sender: 'bob.jones@enterprise.net'
    },
    {
      name: 'karen',
      label: 'Karen Churn Threat',
      desc: 'Refund dispute & public sentiment scraping rules',
      color: 'border-slate-200 hover:border-rose-500 hover:bg-rose-50/20',
      iconColor: 'text-rose-600',
      sender: 'karen.w@retail-co.com'
    },
    {
      name: 'gdpr',
      label: 'GDPR Data Request',
      desc: 'Right to portability compliance & 30-day window',
      color: 'border-slate-200 hover:border-emerald-500 hover:bg-emerald-50/20',
      iconColor: 'text-emerald-600',
      sender: 'marcus.del@fintech-startup.co'
    },
    {
      name: 'security',
      label: 'Ransomware Threat',
      desc: 'Critical extortion alert & auto-reply blocking',
      color: 'border-slate-200 hover:border-red-500 hover:bg-red-50/20',
      iconColor: 'text-red-600',
      sender: 'hacker@anon-collective.net'
    }
  ];

  const handleReplay = async (name: string, sender: string) => {
    try {
      const result = await replayMutation.mutateAsync(name);
      console.log(`Replay scenario ${name} success! Trigger Email ID: ${result.trigger_email_id}`);
      if (result.trigger_email_id) {
        onScenarioTriggered(result.trigger_email_id, sender);
      }
    } catch (err) {
      console.error(`Failed to replay scenario ${name}:`, err);
    }
  };

  return (
    <div className="bg-white border border-slate-200 rounded-xl px-4 py-2.5 shadow-sm flex items-center justify-between gap-4 select-none">
      <div className="flex items-center gap-2 shrink-0">
        <Play className="h-4 w-4 text-indigo-600" />
        <h2 className="text-xs font-extrabold text-slate-700 tracking-wider uppercase">Scenario Injector</h2>
      </div>

      <div className="flex flex-wrap gap-2 flex-1 justify-end">
        {scenarios.map((sc) => {
          const isPending = replayMutation.isPending && replayMutation.variables === sc.name;

          return (
            <button
              key={sc.name}
              onClick={() => handleReplay(sc.name, sc.sender)}
              disabled={replayMutation.isPending}
              className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border text-xs font-bold bg-slate-50 hover:bg-white transition duration-200 ${sc.color} focus:outline-none focus:ring-1 focus:ring-indigo-500 disabled:opacity-40 disabled:pointer-events-none cursor-pointer`}
              title={sc.desc}
            >
              <span className={sc.iconColor}>{sc.label}</span>
              {isPending && (
                <RotateCcw className="h-3 w-3 text-indigo-600 animate-spin" />
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}
