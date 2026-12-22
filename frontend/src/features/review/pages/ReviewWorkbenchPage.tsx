import { useEffect, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  AlertTriangle,
  Check,
  Save,
  ShieldAlert,
  XCircle,
} from 'lucide-react';
import { apiClient } from '../../../shared/api/client';
import {
  SentimentBadge,
  StatusBadge,
  UrgencyBadge,
} from '../../../shared/components/StatusBadge';
import type { TicketStatus } from '../../../shared/types/ticket';

const FILTER_TABS: { label: string; value: TicketStatus }[] = [
  { label: 'Draft Ready', value: 'draft_ready' },
  { label: 'Human Handling', value: 'needs_human' },
  { label: 'Approved', value: 'approved' },
];

export function ReviewWorkbenchPage() {
  const queryClient = useQueryClient();
  const [statusFilter, setStatusFilter] = useState<TicketStatus>('draft_ready');
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [draftText, setDraftText] = useState('');
  const [reviewComment, setReviewComment] = useState('');
  const [feedbackBanner, setFeedbackBanner] = useState<string | null>(null);

  const { data: tickets = [], isLoading } = useQuery({
    queryKey: ['tickets', statusFilter],
    queryFn: () => apiClient.listTickets(statusFilter),
  });

  useEffect(() => {
    if (tickets.length > 0 && !tickets.some((t) => t.ticket_id === selectedId)) {
      setSelectedId(tickets[0].ticket_id);
    } else if (tickets.length === 0) {
      setSelectedId(null);
    }
  }, [tickets, selectedId]);

  const activeTicket = tickets.find((t) => t.ticket_id === selectedId) ?? null;

  useEffect(() => {
    setDraftText(activeTicket?.result?.reply ?? '');
    setReviewComment(activeTicket?.review_comment ?? '');
    setFeedbackBanner(null);
  }, [activeTicket?.ticket_id]);

  const reviewMutation = useMutation({
    mutationFn: (action: 'approve' | 'edit' | 'reject') => {
      if (!activeTicket) throw new Error('No ticket selected');
      return apiClient.reviewTicket(activeTicket.ticket_id, {
        action,
        edited_reply: draftText,
        comment: reviewComment,
      });
    },
    onSuccess: (updated, action) => {
      queryClient.invalidateQueries({ queryKey: ['tickets'] });
      if (action === 'approve') {
        setFeedbackBanner(`Ticket ${updated.ticket_id} marked as approved and visible to the user.`);
      } else if (action === 'edit') {
        setFeedbackBanner(`Draft saved. Ticket ${updated.ticket_id} remains in draft_ready until approved.`);
      } else {
        setFeedbackBanner(`Ticket ${updated.ticket_id} rejected and routed to human handling.`);
      }
    },
  });

  return (
    <div className="flex h-full min-h-0 flex-1 overflow-hidden">
      {/* Left Review Queue */}
      <aside className="flex w-80 shrink-0 flex-col border-r border-slate-200 bg-white">
        <div className="border-b border-slate-200 p-4">
          <h1 className="text-sm font-semibold text-slate-900">Human Review Queue</h1>
          <p className="mt-0.5 text-[11px] text-slate-500">
            Approve, edit, or escalate AI-generated drafts
          </p>

          <div className="mt-3 grid grid-cols-3 gap-1 rounded-lg bg-slate-100 p-1">
            {FILTER_TABS.map((tab) => (
              <button
                key={tab.value}
                type="button"
                onClick={() => setStatusFilter(tab.value)}
                className={`rounded-md px-2 py-1.5 text-[11px] font-medium transition ${
                  statusFilter === tab.value
                    ? 'bg-white text-slate-900 shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        <div className="flex-1 divide-y divide-slate-100 overflow-y-auto">
          {isLoading ? (
            <div className="p-6 text-center text-xs text-slate-400">Loading queue...</div>
          ) : tickets.length === 0 ? (
            <div className="p-6 text-center text-xs text-slate-400">
              No tickets in {statusFilter.replace('_', ' ')}.
            </div>
          ) : (
            tickets.map((t) => (
              <button
                key={t.ticket_id}
                type="button"
                onClick={() => setSelectedId(t.ticket_id)}
                className={`w-full px-4 py-3.5 text-left transition ${
                  t.ticket_id === selectedId ? 'bg-indigo-50/70' : 'hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-xs font-semibold text-slate-900">
                    {t.ticket_id}
                  </span>
                  <UrgencyBadge urgency={t.result?.classification?.urgency} />
                </div>
                <p className="mt-1.5 line-clamp-2 text-xs text-slate-600">{t.message}</p>
              </button>
            ))
          )}
        </div>
      </aside>

      {/* Right Workbench */}
      <section className="flex min-w-0 flex-1 flex-col overflow-y-auto bg-slate-50 p-6">
        {!activeTicket ? (
          <div className="flex flex-1 items-center justify-center text-sm text-slate-500">
            Select a ticket from the review queue.
          </div>
        ) : (
          <div className="mx-auto w-full max-w-3xl space-y-5">
            {/* Header & Badges */}
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <div>
                <div className="flex items-center gap-2.5">
                  <h2 className="font-mono text-base font-semibold text-slate-900">
                    {activeTicket.ticket_id}
                  </h2>
                  <StatusBadge status={activeTicket.status} />
                </div>
                <p className="mt-1 text-xs text-slate-500">
                  Topic: <span className="font-medium text-slate-700">{activeTicket.result?.classification?.topic ?? 'General'}</span> • Customer:{' '}
                  <span className="font-mono">{activeTicket.customer_id}</span>
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <SentimentBadge sentiment={activeTicket.result?.sentiment?.label} />
                <UrgencyBadge urgency={activeTicket.result?.classification?.urgency} />
              </div>
            </div>

            {feedbackBanner && (
              <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-3 text-xs font-medium text-indigo-800">
                {feedbackBanner}
              </div>
            )}

            {/* Customer Message & Classifier Summary */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                Customer Message
              </h3>
              <p className="mt-2 whitespace-pre-wrap text-sm text-slate-800">
                {activeTicket.message}
              </p>
              {activeTicket.result?.classification?.summary && (
                <div className="mt-3 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-600">
                  <span className="font-semibold text-slate-700">Classifier Summary: </span>
                  {activeTicket.result.classification.summary}
                </div>
              )}
            </div>

            {/* QA Agent Report */}
            {activeTicket.result?.qa_notes && (
              <div
                className={`flex items-start gap-3 rounded-2xl border p-4 ${
                  activeTicket.result.qa_flagged
                    ? 'border-rose-200 bg-rose-50 text-rose-900'
                    : 'border-emerald-200 bg-emerald-50 text-emerald-900'
                }`}
              >
                {activeTicket.result.qa_flagged ? (
                  <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-rose-600" />
                ) : (
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                )}
                <div className="text-xs">
                  <p className="font-semibold">Quality Assurance Agent Notes</p>
                  <p className="mt-0.5">{activeTicket.result.qa_notes}</p>
                </div>
              </div>
            )}

            {/* Editable Draft Response */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">
                Generated Response Draft
              </label>
              <textarea
                rows={7}
                value={draftText}
                onChange={(e) => setDraftText(e.target.value)}
                className="w-full rounded-xl border border-slate-300 p-3.5 text-sm leading-relaxed text-slate-800 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />

              <div className="mt-4">
                <label className="mb-1 block text-xs font-medium text-slate-600">
                  Reviewer Comment (Optional)
                </label>
                <input
                  type="text"
                  value={reviewComment}
                  onChange={(e) => setReviewComment(e.target.value)}
                  placeholder="Reason for edit, approval, or escalation..."
                  className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
              </div>

              <div className="mt-5 flex flex-wrap items-center justify-end gap-3 border-t border-slate-100 pt-4">
                <button
                  type="button"
                  disabled={reviewMutation.isPending}
                  onClick={() => reviewMutation.mutate('reject')}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2 text-xs font-semibold text-rose-700 transition hover:bg-rose-100 disabled:opacity-50"
                >
                  <XCircle className="h-4 w-4" />
                  Reject → Human Handling
                </button>

                <button
                  type="button"
                  disabled={reviewMutation.isPending}
                  onClick={() => reviewMutation.mutate('edit')}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                >
                  <Save className="h-4 w-4" />
                  Save Edit (Keep Draft Ready)
                </button>

                <button
                  type="button"
                  disabled={reviewMutation.isPending}
                  onClick={() => reviewMutation.mutate('approve')}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-4 py-2 text-xs font-semibold text-white transition hover:bg-emerald-700 disabled:opacity-50"
                >
                  <Check className="h-4 w-4" />
                  Approve Response
                </button>
              </div>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
