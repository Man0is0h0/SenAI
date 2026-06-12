'use client';

import React from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar
} from 'recharts';

// Sentiment Line Chart Component
interface SentimentChartProps {
  data: Array<{ timestamp: string; sentiment_score: number }>;
}

export function SentimentTrendChart({ data = [] }: SentimentChartProps) {
  const chartData = data.map((item, index) => {
    const d = new Date(item.timestamp);
    const dateStr = d.toLocaleDateString([], { month: 'short', day: 'numeric' });
    const timeStr = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: false });
    return {
      name: `${dateStr} ${timeStr}`,
      Sentiment: parseFloat(item.sentiment_score.toFixed(2)),
      Step: index + 1
    };
  });

  return (
    <div className="h-[260px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <defs>
            <linearGradient id="colorSentiment" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#6366f1" stopOpacity={0.15} />
              <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
            </linearGradient>
          </defs>
          <XAxis dataKey="name" stroke="#64748b" fontSize={10} tickLine={false} />
          <YAxis domain={[-1, 1]} stroke="#64748b" fontSize={10} tickLine={false} />
          <Tooltip
            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', boxShadow: '0 1px 3px 0 rgba(0,0,0,0.05)' }}
            labelStyle={{ color: '#64748b', fontSize: '11px', fontWeight: 'bold' }}
            itemStyle={{ color: '#0f172a', fontSize: '11px' }}
          />
          <Area type="monotone" dataKey="Sentiment" stroke="#6366f1" strokeWidth={2.5} fillOpacity={1} fill="url(#colorSentiment)" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

// Category Distribution Pie Chart
interface CategoryPieProps {
  data: Array<{ category: string; count: number }>;
}

export function CategoryPieChart({ data = [] }: CategoryPieProps) {
  const COLORS = ['#6366f1', '#a855f7', '#ef4444', '#10b981', '#3b82f6', '#f59e0b', '#64748b'];

  const chartData = data.map((item) => ({
    name: item.category,
    value: item.count
  }));

  if (chartData.length === 0) {
    return <div className="text-center text-xs text-slate-400 py-20">No category data.</div>;
  }

  return (
    <div className="h-[260px] w-full flex items-center justify-center relative">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={85}
            paddingAngle={3}
            dataKey="value"
          >
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} stroke="#ffffff" strokeWidth={2} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', boxShadow: '0 1px 3px 0 rgba(0,0,0,0.05)' }}
            itemStyle={{ color: '#0f172a', fontSize: '11px' }}
          />
        </PieChart>
      </ResponsiveContainer>
      
      {/* Legend list overlay */}
      <div className="absolute bottom-0 flex flex-wrap justify-center gap-x-4 gap-y-1 max-w-xs mx-auto">
        {chartData.map((entry, index) => (
          <div key={entry.name} className="flex items-center gap-1.5 text-[10px] text-slate-500 font-semibold">
            <span className="h-2 w-2 rounded-full shrink-0" style={{ backgroundColor: COLORS[index % COLORS.length] }} />
            <span>{entry.name} ({entry.value})</span>
          </div>
        ))}
      </div>
    </div>
  );
}

// Churn Risk Accounts Bar Chart
interface ChurnChartProps {
  data: Array<{ company: string; churn_risk_score: number }>;
}

export function ChurnRiskBarChart({ data = [] }: ChurnChartProps) {
  const chartData = data.slice(0, 5).map((item) => ({
    name: item.company || 'Unknown',
    'Risk %': Math.round(item.churn_risk_score * 100)
  }));

  if (chartData.length === 0) {
    return <div className="text-center text-xs text-slate-400 py-20">No churn alerts.</div>;
  }

  return (
    <div className="h-[260px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <XAxis dataKey="name" stroke="#64748b" fontSize={10} tickLine={false} />
          <YAxis domain={[0, 100]} stroke="#64748b" fontSize={10} tickLine={false} />
          <Tooltip
            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', boxShadow: '0 1px 3px 0 rgba(0,0,0,0.05)' }}
            itemStyle={{ color: '#0f172a', fontSize: '11px' }}
          />
          <Bar dataKey="Risk %" radius={[4, 4, 0, 0]}>
            {chartData.map((entry, index) => {
              const risk = entry['Risk %'];
              const fill = risk >= 60 ? '#ef4444' : risk >= 40 ? '#f59e0b' : '#10b981';
              return <Cell key={`cell-${index}`} fill={fill} />;
            })}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
