import { useEffect, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import type { SSEStageState, Ticket } from '../../../shared/types/ticket';

const BASE_STAGES: Omit<SSEStageState, 'status'>[] = [
  {
    key: 'sentiment',
    label: 'Sentiment Analysis',
    description: 'Local Hugging Face tone detection',
  },
  {
    key: 'classifier',
    label: 'Ticket Classifier Agent',
    description: 'Topic, urgency, summary & escalation',
  },
  {
    key: 'knowledge_analyst',
    label: 'Knowledge Analyst Agent',
    description: 'Chroma RAG & Hugging Face embeddings',
  },
  {
    key: 'response_writer',
    label: 'Response Writer Agent',
    description: 'Drafting context-aware customer reply',
  },
  {
    key: 'qa',
    label: 'Quality Assurance Agent',
    description: 'Accuracy, clarity, policy & safety check',
  },
];

function buildStagesFromTicket(ticket: Ticket | null): SSEStageState[] {
  if (!ticket) {
    return BASE_STAGES.map((s) => ({ ...s, status: 'queued' }));
  }

  if (ticket.status === 'new' || ticket.status === 'processing') {
    return BASE_STAGES.map((s, idx) => ({
      ...s,
      status: idx === 0 ? 'running' : 'queued',
    }));
  }

  // Ticket has completed the CrewAI pipeline (draft_ready, approved, needs_human, rejected)
  const trace = ticket.result?.workflow_trace ?? [];
  return BASE_STAGES.map((s, idx) => {
    const matched = trace[idx];
    return {
      ...s,
      status: 'completed',
      durationMs: matched?.duration_ms,
      meta: matched?.output_summary,
    };
  });
}

export function useTicketSSE(ticket: Ticket | null) {
  const queryClient = useQueryClient();
  const [stages, setStages] = useState<SSEStageState[]>(() => buildStagesFromTicket(ticket));
  const [connectionState, setConnectionState] = useState<'idle' | 'live' | 'completed'>('idle');

  useEffect(() => {
    setStages(buildStagesFromTicket(ticket));

    if (!ticket) {
      setConnectionState('idle');
      return;
    }

    const isActivePipeline = ticket.status === 'new' || ticket.status === 'processing';
    if (!isActivePipeline) {
      setConnectionState('completed');
      return;
    }

    // Live API mode uses the ticket list's five-second polling interval. A future
    // SSE endpoint can replace this without changing the monitor component.
    setConnectionState('live');
  }, [ticket?.ticket_id, ticket?.status, queryClient]);

  const completedCount = stages.filter((s) => s.status === 'completed').length;
  const progressPercent = Math.round((completedCount / stages.length) * 100);

  return { stages, connectionState, progressPercent };
}
