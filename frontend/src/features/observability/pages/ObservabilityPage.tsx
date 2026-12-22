import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ArrowRight, CheckCircle2, Database, FileText, Gauge } from 'lucide-react';
import { apiClient } from '../../../shared/api/client';
import { StatusBadge } from '../../../shared/components/StatusBadge';

function MetricCard({
  label,
  value,
  subtitle,
}: {
  label: string;
  value: number | null;
  subtitle: string;
}) {
  const pct = value !== null ? Math.round(value * 100) : null;
  const color =
    value === null
      ? 'text-slate-400'
      : value >= 0.85
      ? 'text-emerald-600'
      : value >= 0.7
      ? 'text-amber-600'
      : 'text-rose-600';

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-slate-500">{label}</span>
        <Gauge className="h-4 w-4 text-slate-400" />
      </div>
      <p className={`mt-2 text-3xl font-bold tracking-tight ${color}`}>
        {value !== null ? value.toFixed(2) : '—'}
      </p>
      <p className="mt-1 text-[11px] text-slate-400">
        {pct !== null ? `${pct}% • ${subtitle}` : subtitle}
      </p>
    </div>
  );
}

export function ObservabilityPage() {
  const { data: tickets = [] } = useQuery({
    queryKey: ['tickets'],
    queryFn: () => apiClient.listTickets(),
  });

  const [selectedId, setSelectedId] = useState<string>('');

  useEffect(() => {
    if (!selectedId && tickets.length > 0) {
      setSelectedId(tickets[0].ticket_id);
    }
  }, [tickets, selectedId]);

  const { data: traceData } = useQuery({
    queryKey: ['ticket-trace', selectedId],
    queryFn: () => apiClient.getTicketTrace(selectedId),
    enabled: Boolean(selectedId),
  });

  const selectedTicket = tickets.find((t) => t.ticket_id === selectedId) ?? null;
  const ragas = traceData?.ragas ?? selectedTicket?.result?.ragas ?? null;
  const trace = traceData?.workflow_trace ?? selectedTicket?.result?.workflow_trace ?? [];
  const chunks = traceData?.knowledge_sources ?? selectedTicket?.result?.knowledge_sources ?? [];

  return (
    <div className="flex-1 overflow-y-auto bg-slate-50 p-8">
      <div className="mx-auto max-w-6xl space-y-6">
        {/* Header & Ticket Selector */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <span className="inline-flex items-center rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
              Admin Only • RAGAS &amp; Internal Flow
            </span>
            <h1 className="mt-2 text-2xl font-semibold text-slate-900">
              Internal Pipeline &amp; RAGAS Observability
            </h1>
            <p className="mt-0.5 text-sm text-slate-500">
              Inspect Hugging Face sentiment, 4-agent CrewAI execution trace, Chroma RAG chunks, and RAGAS evaluation metrics.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <label className="text-xs font-medium text-slate-600">Inspect Ticket:</label>
            <select
              value={selectedId}
              onChange={(e) => setSelectedId(e.target.value)}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 font-mono text-xs font-medium text-slate-800 outline-none focus:border-indigo-500"
            >
              {tickets.map((t) => (
                <option key={t.ticket_id} value={t.ticket_id}>
                  {t.ticket_id} ({t.status})
                </option>
              ))}
            </select>
            {selectedTicket && <StatusBadge status={selectedTicket.status} />}
          </div>
        </div>

        {/* RAGAS Scorecards */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <MetricCard
            label="Faithfulness"
            value={ragas?.faithfulness ?? null}
            subtitle="Groundedness in retrieved Chroma context"
          />
          <MetricCard
            label="Answer Relevancy"
            value={ragas?.answer_relevancy ?? null}
            subtitle="Alignment with customer query"
          />
          <MetricCard
            label="Context Precision"
            value={ragas?.context_precision ?? null}
            subtitle="Signal-to-noise in top-k chunks"
          />
          <MetricCard
            label="Context Recall"
            value={ragas?.context_recall ?? null}
            subtitle="Coverage of required facts"
          />
        </div>

        {/* Internal Execution Pipeline */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900">
            Internal Sequential Execution Trace
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Step-by-step agent handoff, latency, and output summary for {selectedId || '—'}
          </p>

          {trace.length === 0 ? (
            <p className="mt-4 text-xs text-slate-400">
              No trace recorded yet for this ticket.
            </p>
          ) : (
            <div className="mt-5 grid grid-cols-1 gap-3 md:grid-cols-5">
              {trace.map((step, idx) => (
                <div key={step.stage} className="relative flex items-stretch">
                  <div className="flex flex-1 flex-col justify-between rounded-xl border border-slate-200 bg-slate-50/70 p-3.5">
                    <div>
                      <div className="flex items-center justify-between gap-1">
                        <span className="text-[11px] font-bold uppercase tracking-wider text-indigo-600">
                          Step {idx + 1}
                        </span>
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
                      </div>
                      <p className="mt-1 text-xs font-semibold text-slate-900">
                        {step.stage}
                      </p>
                      <p className="text-[11px] text-slate-500">{step.agent}</p>
                      {step.output_summary && (
                        <p className="mt-2 rounded bg-white p-2 text-[11px] leading-snug text-slate-700 shadow-2xs">
                          {step.output_summary}
                        </p>
                      )}
                    </div>
                    {step.duration_ms !== undefined && (
                      <p className="mt-2 font-mono text-[10px] text-slate-400">
                        Latency: {step.duration_ms} ms
                      </p>
                    )}
                  </div>

                  {idx < trace.length - 1 && (
                    <ArrowRight className="mx-1 hidden h-4 w-4 shrink-0 self-center text-slate-300 md:block" />
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Chroma RAG Chunk Inspector */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center gap-2">
            <Database className="h-4 w-4 text-indigo-600" />
            <h2 className="text-sm font-semibold text-slate-900">
              Chroma Vector Store — Retrieved Knowledge Chunks
            </h2>
          </div>

          {chunks.length === 0 ? (
            <p className="mt-4 text-xs text-slate-400">
              No retrieved chunks attached to this ticket.
            </p>
          ) : (
            <div className="mt-4 space-y-3">
              {chunks.map((chunk, i) => (
                <div
                  key={`${chunk.source}-${i}`}
                  className="rounded-xl border border-slate-200 bg-slate-50 p-4"
                >
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2 text-xs font-semibold text-slate-800">
                      <FileText className="h-3.5 w-3.5 text-indigo-500" />
                      <span>{chunk.source}</span>
                      {chunk.page !== undefined && (
                        <span className="rounded bg-slate-200 px-1.5 py-0.5 text-[10px] text-slate-700">
                          Page {chunk.page}
                        </span>
                      )}
                    </div>
                    <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 font-mono text-[11px] font-semibold text-indigo-700">
                      Similarity: {chunk.score.toFixed(2)}
                    </span>
                  </div>
                  <p className="mt-2 text-xs leading-relaxed text-slate-600">
                    {chunk.content}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
