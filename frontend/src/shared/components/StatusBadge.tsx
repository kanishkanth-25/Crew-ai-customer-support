import type { SentimentLabel, TicketStatus } from '../types/ticket';

const STATUS_STYLES: Record<TicketStatus, { label: string; classes: string; dot: string }> = {
  new: {
    label: 'New',
    classes: 'bg-slate-100 text-slate-700 border-slate-200',
    dot: 'bg-slate-400',
  },
  processing: {
    label: 'Processing',
    classes: 'bg-blue-50 text-blue-700 border-blue-200',
    dot: 'bg-blue-500 animate-pulse',
  },
  draft_ready: {
    label: 'Draft Ready',
    classes: 'bg-amber-50 text-amber-800 border-amber-200',
    dot: 'bg-amber-500',
  },
  approved: {
    label: 'Approved',
    classes: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    dot: 'bg-emerald-500',
  },
  needs_human: {
    label: 'Human Handling',
    classes: 'bg-rose-50 text-rose-700 border-rose-200',
    dot: 'bg-rose-500',
  },
  rejected: {
    label: 'Rejected',
    classes: 'bg-rose-50 text-rose-700 border-rose-200',
    dot: 'bg-rose-500',
  },
};

export function StatusBadge({ status }: { status: TicketStatus }) {
  const cfg = STATUS_STYLES[status] ?? STATUS_STYLES.new;
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${cfg.classes}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${cfg.dot}`} />
      {cfg.label}
    </span>
  );
}

export function SentimentBadge({ sentiment }: { sentiment?: SentimentLabel }) {
  if (!sentiment) return null;
  const map: Record<SentimentLabel, string> = {
    positive: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    neutral: 'bg-slate-100 text-slate-700 border-slate-200',
    negative: 'bg-rose-50 text-rose-700 border-rose-200',
  };
  return (
    <span
      className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium capitalize ${map[sentiment]}`}
    >
      Sentiment: {sentiment}
    </span>
  );
}

export function UrgencyBadge({ urgency }: { urgency?: string }) {
  if (!urgency) return null;
  const norm = urgency.toLowerCase();
  const classes =
    norm === 'critical' || norm === 'high'
      ? 'bg-rose-50 text-rose-700 border-rose-200'
      : norm === 'medium'
      ? 'bg-amber-50 text-amber-800 border-amber-200'
      : 'bg-slate-100 text-slate-700 border-slate-200';
  return (
    <span
      className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium capitalize ${classes}`}
    >
      Urgency: {urgency}
    </span>
  );
}
