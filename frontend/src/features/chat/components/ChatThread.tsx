import { AlertTriangle, Bot, Clock, Lock, User as UserIcon } from 'lucide-react';
import { StatusBadge } from '../../../shared/components/StatusBadge';
import type { Ticket, UserRole } from '../../../shared/types/ticket';

interface ChatThreadProps {
  ticket: Ticket | null;
  role: UserRole;
}

export function ChatThread({ ticket, role }: ChatThreadProps) {
  if (!ticket) {
    return (
      <div className="flex flex-1 items-center justify-center bg-slate-50 p-8 text-center">
        <div>
          <p className="text-sm font-medium text-slate-700">No ticket selected</p>
          <p className="mt-1 text-xs text-slate-500">
            Choose a ticket from the left list to view the conversation and workflow monitor.
          </p>
        </div>
      </div>
    );
  }

  const isApproved = ticket.status === 'approved';
  const isDraftReady = ticket.status === 'draft_ready';
  const isHumanHandling = ticket.status === 'needs_human' || ticket.status === 'rejected';
  const isProcessing = ticket.status === 'new' || ticket.status === 'processing';

  return (
    <section className="flex min-w-0 flex-1 flex-col bg-slate-50">
      {/* Thread Header */}
      <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-3.5">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="font-mono text-sm font-semibold text-slate-900">
              {ticket.ticket_id}
            </h1>
            <StatusBadge status={ticket.status} />
          </div>
          <p className="mt-0.5 text-xs text-slate-500">
            Customer ID: <span className="font-mono">{ticket.customer_id}</span>
          </p>
        </div>

        {role === 'customer' && (
          <span className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-[11px] font-medium text-slate-600">
            <Lock className="h-3 w-3 text-slate-400" />
            Read-Only Ticket Access
          </span>
        )}
      </header>

      {/* Messages */}
      <div className="flex-1 space-y-5 overflow-y-auto p-6">
        {/* Customer Original Message */}
        <div className="flex items-start gap-3">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-200 text-slate-700">
            <UserIcon className="h-4 w-4" />
          </div>
          <div className="max-w-2xl rounded-2xl rounded-tl-none border border-slate-200 bg-white px-4 py-3 shadow-xs">
            <div className="mb-1 flex items-center gap-2">
              <span className="text-xs font-semibold text-slate-900">Customer Request</span>
              {ticket.created_at && (
                <span className="text-[11px] text-slate-400">
                  {new Date(ticket.created_at).toLocaleString()}
                </span>
              )}
            </div>
            <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-700">
              {ticket.message}
            </p>
          </div>
        </div>

        {/* Processing State */}
        {isProcessing && (
          <div className="flex items-center gap-3 rounded-xl border border-blue-200 bg-blue-50 px-4 py-3 text-xs text-blue-800">
            <Clock className="h-4 w-4 shrink-0 animate-pulse text-blue-600" />
            <span>
              CrewAI agents are analyzing sentiment, querying Chroma RAG, and drafting a response. Watch the workflow monitor on the right.
            </span>
          </div>
        )}

        {/* Draft Ready State: Hidden from User until Admin Approves */}
        {isDraftReady && role === 'customer' && (
          <div className="flex items-center gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3.5 text-xs text-amber-900">
            <Clock className="h-4 w-4 shrink-0 text-amber-600" />
            <div>
              <p className="font-semibold">Response Draft Ready — Pending Human Review</p>
              <p className="mt-0.5 text-amber-800">
                Our support specialist is reviewing the AI-prepared response. It will appear here once approved.
              </p>
            </div>
          </div>
        )}

        {/* Draft Preview for Admin/Agent */}
        {isDraftReady && role !== 'customer' && ticket.result?.reply && (
          <div className="flex items-start gap-3">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-amber-100 text-amber-700">
              <Bot className="h-4 w-4" />
            </div>
            <div className="max-w-2xl rounded-2xl rounded-tl-none border border-amber-200 bg-amber-50/60 px-4 py-3">
              <p className="mb-1 text-xs font-semibold text-amber-900">
                AI Draft (Not Yet Visible to User — Approve in Review Workbench)
              </p>
              <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-800">
                {ticket.result.reply}
              </p>
            </div>
          </div>
        )}

        {/* Human Handling / Escalated */}
        {isHumanHandling && (
          <div className="flex items-center gap-3 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3.5 text-xs text-rose-900">
            <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600" />
            <div>
              <p className="font-semibold">Assigned to Human Specialist</p>
              <p className="mt-0.5 text-rose-800">
                This case was flagged for direct human handling and will be answered by a support specialist.
              </p>
            </div>
          </div>
        )}

        {/* Approved Response (Visible to Both User and Admin) */}
        {isApproved && ticket.result?.reply && (
          <div className="flex items-start gap-3">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-white">
              <Bot className="h-4 w-4" />
            </div>
            <div className="max-w-2xl rounded-2xl rounded-tl-none border border-indigo-200 bg-white px-4 py-3 shadow-xs">
              <div className="mb-1 flex items-center gap-2">
                <span className="text-xs font-semibold text-indigo-700">
                  Approved Support Response
                </span>
                <span className="rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-medium text-emerald-700">
                  Verified
                </span>
              </div>
              <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-800">
                {ticket.result.reply}
              </p>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
