export type ContactStatus = 'VIP' | 'Blocked' | 'Active' | 'Churned';
export type ThreadStatus = 'Open' | 'Resolved' | 'Escalated' | 'Ignored';
export type EmailStatus = 'Received' | 'Processing' | 'Replied' | 'Escalated' | 'Ignored';
export type ActionType = 'Auto-Reply' | 'Escalate' | 'Legal-Flag' | 'Ticket-Created' | 'Ignored';

export interface Contact {
  id: number;
  email: string;
  name: string;
  company: string;
  status: ContactStatus;
  account_value: number;
  churn_risk_score: number;
  created_at: string;
  last_contact_at?: string;
}

export interface Email {
  id: number;
  thread_id: string;
  message_id: string;
  sender: string;
  subject: string;
  body: string;
  timestamp: string;
  sentiment_score?: number;
  category?: string;
  urgency?: 'Critical' | 'High' | 'Medium' | 'Low';
  requires_human: boolean;
  confidence?: number;
  raw_entities?: string; // Serialized JSON string
  status: EmailStatus;
  reasoning_trace?: Array<{ step: number; thought: string; action: string; observation: string }>;
  proposed_reply?: string;
  final_action?: string;
}

export interface RagChunk {
  source: string;
  section: string;
  chunk_text: string;
  similarity_score?: number;
}

export interface Thread {
  id: number;
  thread_id: string;
  subject: string;
  sender_email: string;
  first_seen_at: string;
  last_updated_at: string;
  status: ThreadStatus;
  assigned_to?: string;
  emails?: Email[];
  contact?: Contact;
  rag_context?: RagChunk[];
  emails_count?: number;
  last_email?: {
    id: number;
    body: string;
    sentiment_score?: number;
    category?: string;
    urgency?: 'Critical' | 'High' | 'Medium' | 'Low';
    requires_human: boolean;
    status: EmailStatus;
    timestamp: string;
  };
}

export interface Action {
  id: number;
  email_id: number;
  agent_reasoning_log: string; // JSON string with thoughts/actions/observations
  action_type: ActionType;
  proposed_content?: string;
  is_approved: boolean;
  approved_by?: string;
  executed_at?: string;
}

export interface WebSocketEvent {
  event_type: 'EmailIngested' | 'ClassificationCompleted' | 'AgentActionCreated' | 'EscalationTriggered' | 'ReplyApproved';
  timestamp: string;
  data: Record<string, any>;
}

export interface AnalyticsSummary {
  processed_count: number;
  escalation_count: number;
  auto_resolution_count: number;
  human_review_count: number;
  security_incident_count: number;
}
