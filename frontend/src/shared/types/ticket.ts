export type UserRole = 'admin' | 'agent' | 'customer';

export type TicketStatus =
  | 'new'
  | 'processing'
  | 'draft_ready'
  | 'needs_human'
  | 'approved'
  | 'rejected';

export type SentimentLabel = 'positive' | 'neutral' | 'negative';

export interface AuthUser {
  user_id: string;
  email: string;
  role: UserRole;
}

export interface ClassificationResult {
  topic?: string;
  urgency?: 'low' | 'medium' | 'high' | 'critical' | string;
  summary?: string;
  escalation_needed?: boolean;
}

export interface KnowledgeChunk {
  source: string;
  score: number;
  content: string;
  page?: number;
}

export interface WorkflowTraceStep {
  stage: string;
  agent: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  duration_ms?: number;
  output_summary?: string;
  details?: Record<string, unknown>;
}

export interface RagasMetrics {
  faithfulness: number;
  answer_relevancy: number;
  context_precision: number;
  context_recall: number;
}

export interface TicketResult {
  reply?: string;
  approved?: boolean;
  sentiment?: {
    label: SentimentLabel;
    score: number;
  };
  classification?: ClassificationResult;
  knowledge_sources?: KnowledgeChunk[];
  qa_notes?: string;
  qa_flagged?: boolean;
  workflow_trace?: WorkflowTraceStep[];
  ragas?: RagasMetrics;
}

export interface Ticket {
  ticket_id: string;
  customer_id: string;
  message: string;
  status: TicketStatus;
  created_at?: string;
  updated_at?: string;
  reviewed_by?: string | null;
  review_comment?: string | null;
  result?: TicketResult | null;
}

export type SSEStageKey =
  | 'sentiment'
  | 'classifier'
  | 'knowledge_analyst'
  | 'response_writer'
  | 'qa';

export interface SSEStageState {
  key: SSEStageKey;
  label: string;
  description: string;
  status: 'queued' | 'running' | 'completed' | 'error';
  meta?: string;
  durationMs?: number;
}
