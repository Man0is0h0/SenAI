'use client';

import React from 'react';
import {
  useAnalyticsQuery,
  useCategoryBreakdownQuery,
  useSentimentTrendQuery,
  useChurnRisksQuery,
  useSecurityIncidentsQuery
} from '../../hooks/useCrmApi';
import {
  SentimentTrendChart,
  CategoryPieChart,
  ChurnRiskBarChart
} from '../../components/AnalyticsCharts';
import { ShieldAlert, BarChart3, TrendingUp, AlertOctagon, UserX, Clock } from 'lucide-react';

export default function AnalyticsDashboard() {
  // Query backend data
  const { data: stats, isPending: isStatsPending } = useAnalyticsQuery();
  const { data: breakdownData, isPending: isBreakdownPending } = useCategoryBreakdownQuery();
  const { data: trendData, isPending: isTrendPending } = useSentimentTrendQuery();
  const { data: churnData, isPending: isChurnPending } = useChurnRisksQuery();
  const { data: securityData, isPending: isSecurityPending } = useSecurityIncidentsQuery();

  const isAnyPending =
    isStatsPending || isBreakdownPending || isTrendPending || isChurnPending || isSecurityPending;

  return (
    <div className="flex flex-col gap-6 flex-1 min-h-0">
      
      {/* 1. Header Grid Metrics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-4">
        {/* Processed Count */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div className="flex flex-col">
            <span className="text-[10px] text-slate-400 font-extrabold uppercase tracking-wider">Emails Processed</span>
            <span className="text-xl font-black text-slate-800 mt-1">
              {isStatsPending ? '...' : stats?.processed_count || 0}
            </span>
          </div>
          <BarChart3 className="h-6 w-6 text-indigo-600 opacity-80" />
        </div>

        {/* Escalations Count */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div className="flex flex-col">
            <span className="text-[10px] text-slate-400 font-extrabold uppercase tracking-wider">Escalated review</span>
            <span className="text-xl font-black text-rose-600 mt-1">
              {isStatsPending ? '...' : stats?.escalation_count || 0}
            </span>
          </div>
          <ShieldAlert className="h-6 w-6 text-rose-500 opacity-80" />
        </div>

        {/* Auto Resolutions */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div className="flex flex-col">
            <span className="text-[10px] text-slate-400 font-extrabold uppercase tracking-wider">Auto Resolved</span>
            <span className="text-xl font-black text-green-600 mt-1">
              {isStatsPending ? '...' : stats?.auto_resolution_count || 0}
            </span>
          </div>
          <TrendingUp className="h-6 w-6 text-green-500 opacity-80" />
        </div>

        {/* Human Reviews Required */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div className="flex flex-col">
            <span className="text-[10px] text-slate-400 font-extrabold uppercase tracking-wider">Human Reviews</span>
            <span className="text-xl font-black text-amber-600 mt-1">
              {isStatsPending ? '...' : stats?.human_review_count || 0}
            </span>
          </div>
          <UserX className="h-6 w-6 text-amber-500 opacity-80" />
        </div>

        {/* Security Incidents */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div className="flex flex-col">
            <span className="text-[10px] text-slate-400 font-extrabold uppercase tracking-wider">Security Threats</span>
            <span className="text-xl font-black text-red-600 mt-1">
              {isStatsPending ? '...' : stats?.security_incident_count || 0}
            </span>
          </div>
          <AlertOctagon className="h-6 w-6 text-red-500 opacity-80" />
        </div>
      </div>

      {isAnyPending ? (
        <div className="text-center text-xs text-slate-400 py-20 animate-pulse">
          Retrieving executive metrics summaries...
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-12 gap-6 items-start">
          
          {/* 2. Sentiment Trend Chart */}
          <div className="md:col-span-8 bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col gap-4">
            <div className="flex items-center justify-between select-none">
              <h3 className="text-xs font-black text-slate-700 uppercase tracking-widest flex items-center gap-1.5">
                <TrendingUp className="h-4 w-4 text-indigo-600" />
                <span>Customer Sentiment Slope (30 Days)</span>
              </h3>
              <span className="text-[10px] text-slate-400 font-bold">Line points: {trendData?.trend_data?.length || 0}</span>
            </div>
            
            <SentimentTrendChart data={trendData?.trend_data || []} />
          </div>

          {/* 3. Category Breakdown Pie */}
          <div className="md:col-span-4 bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col gap-4">
            <h3 className="text-xs font-black text-slate-700 uppercase tracking-widest flex items-center gap-1.5 select-none">
              <BarChart3 className="h-4 w-4 text-indigo-600" />
              <span>Category Volume Breakdown</span>
            </h3>
            
            <CategoryPieChart data={breakdownData?.breakdown || []} />
          </div>

          {/* 4. Churn Risk Bar Widget */}
          <div className="md:col-span-6 bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col gap-4">
            <h3 className="text-xs font-black text-slate-700 uppercase tracking-widest flex items-center gap-1.5 select-none">
              <UserX className="h-4 w-4 text-indigo-600" />
              <span>Top Churn Danger Accounts (risk &gt;= 40%)</span>
            </h3>
            
            <ChurnRiskBarChart data={churnData?.contacts || []} />
          </div>

          {/* 5. Security Incidents Logs list */}
          <div className="md:col-span-6 bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col gap-4 self-stretch">
            <h3 className="text-xs font-black text-slate-700 uppercase tracking-widest flex items-center gap-1.5 select-none">
              <AlertOctagon className="h-4 w-4 text-red-500" />
              <span>Critical Security Log Tracker</span>
            </h3>

            <div className="overflow-y-auto max-h-[260px] custom-scrollbar flex flex-col gap-2 font-mono text-[10px]">
              {!securityData?.incidents || securityData.incidents.length === 0 ? (
                <div className="text-center text-slate-400 italic py-10 font-sans select-none">
                  No active security threats logged.
                </div>
              ) : (
                securityData.incidents.map((inc) => {
                  const dateStr = new Date(inc.timestamp).toLocaleString();
                  return (
                    <div
                      key={inc.id}
                      className="bg-slate-50 border border-slate-200 rounded-lg p-2.5 flex items-center justify-between gap-4"
                    >
                      <div className="flex flex-col gap-1 truncate">
                        <span className="text-red-700 font-extrabold truncate">
                          [Ransomware Alert] {inc.sender}
                        </span>
                        <span className="text-slate-600 font-medium truncate">"{inc.subject}"</span>
                      </div>
                      
                      <div className="flex flex-col items-end gap-1 shrink-0 text-right">
                        <span className="text-rose-700 font-black text-[9px] bg-rose-50 border border-rose-200 px-1.5 py-0.5 rounded uppercase leading-none select-none">
                          {inc.urgency}
                        </span>
                        <span className="text-slate-400 text-[8px] flex items-center gap-1 font-semibold">
                          <Clock className="h-2.5 w-2.5" />
                          <span>{dateStr}</span>
                        </span>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>

        </div>
      )}

    </div>
  );
}
