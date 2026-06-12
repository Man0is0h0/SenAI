import { Thread, Email, AnalyticsSummary, RagChunk } from '../types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const errorDetails = await response.json().catch(() => ({}));
    throw new Error(errorDetails.detail || `HTTP error! status: ${response.status}`);
  }
  return response.json();
}

export const apiService = {
  // Inbox thread list
  getThreads: async (params: {
    category?: string;
    urgency?: string;
    sentiment?: string;
    status?: string;
    search?: string;
    page?: number;
    limit?: number;
  } = {}): Promise<{ total: number; page: number; limit: number; threads: Thread[] }> => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, val]) => {
      if (val !== undefined && val !== '') {
        query.append(key, String(val));
      }
    });
    const response = await fetch(`${BASE_URL}/api/threads?${query.toString()}`);
    return handleResponse(response);
  },

  // Thread detail with dynamic RAG context
  getThreadDetails: async (email: string): Promise<{ status: string; contact_email: string; threads: { thread: any; emails: Email[]; rag_context: RagChunk[] }[] }> => {
    const response = await fetch(`${BASE_URL}/api/threads/${encodeURIComponent(email)}`);
    return handleResponse(response);
  },

  // Run autonomous agent pipeline
  runAgent: async (emailId: number): Promise<{
    status: string;
    email_id: number;
    final_action: string;
    requires_human: boolean;
    draft_reply?: string;
    escalation_reason?: string;
    reasoning_trace: Array<{ step: number; thought: string; action: string; observation: string }>;
  }> => {
    const response = await fetch(`${BASE_URL}/api/agent/run/${emailId}`, {
      method: 'POST',
    });
    return handleResponse(response);
  },

  // Scenario Replay execution
  replayScenario: async (scenarioName: string): Promise<{
    status: string;
    scenario: string;
    emails_ingested: number;
    trigger_email_id: number;
  }> => {
    const response = await fetch(`${BASE_URL}/api/demo/replay/${scenarioName}`, {
      method: 'POST',
    });
    return handleResponse(response);
  },

  // Analytics stats
  getAnalyticsStats: async (): Promise<AnalyticsSummary> => {
    const response = await fetch(`${BASE_URL}/api/analytics/stats`);
    return handleResponse(response);
  },

  // Category breakdown counts
  getCategoryBreakdown: async (): Promise<{ status: string; breakdown: Array<{ category: string; count: number }> }> => {
    const response = await fetch(`${BASE_URL}/api/analytics/category-breakdown`);
    return handleResponse(response);
  },

  // Sentiment trends over time
  getSentimentTrend: async (sender?: string, days = 30): Promise<{
    status: string;
    sender: string;
    days: number;
    trend_data: Array<{ email_id: number; sender: string; timestamp: string; sentiment_score: number }>;
  }> => {
    const query = new URLSearchParams();
    if (sender) query.append('sender', sender);
    query.append('days', String(days));
    const response = await fetch(`${BASE_URL}/api/analytics/sentiment-trend?${query.toString()}`);
    return handleResponse(response);
  },

  // Churn risk accounts
  getChurnRisks: async (): Promise<{ status: string; contacts: any[] }> => {
    const response = await fetch(`${BASE_URL}/api/analytics/churn-risk`);
    return handleResponse(response);
  },

  // Security logs
  getSecurityIncidents: async (): Promise<{ status: string; incidents: any[] }> => {
    const response = await fetch(`${BASE_URL}/api/analytics/security-incidents`);
    return handleResponse(response);
  },

  // Raw mock ingestion
  ingestEmail: async (payload: {
    message_id: string;
    thread_id: string;
    sender: string;
    subject: string;
    body: string;
    timestamp: string;
  }): Promise<{ status: string; email_id: number; job_id: string }> => {
    const response = await fetch(`${BASE_URL}/api/ingest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    return handleResponse(response);
  }
};
