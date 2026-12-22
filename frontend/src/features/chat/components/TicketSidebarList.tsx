import { useState } from 'react';
import { Search } from 'lucide-react';
import { StatusBadge } from '../../../shared/components/StatusBadge';
import type { Ticket } from '../../../shared/types/ticket';

interface TicketSidebarListProps {
  tickets: Ticket[];
  selectedId: string | null;
  onSelect: (ticketId: string) => void;
  isCustomer: boolean;
}

export function TicketSidebarList({
  tickets,
  selectedId,
  onSelect,
  isCustomer,
}: TicketSidebarListProps) {
  const [query, setQuery] = useState('');

  const filtered = tickets.filter(
    (t) =>
      t.ticket_id.toLowerCase().includes(query.toLowerCase()) ||
      t.message.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <aside className="flex w-80 shrink-0 flex-col border-r border-slate-200 bg-white">
      <div className="border-b border-slate-200 p-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">
            {isCustomer ? 'Assigned Tickets' : 'All Support Tickets'}
          </h2>
          <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600">
            {tickets.length}
          </span>
        </div>
        <p className="mt-0.5 text-[11px] text-slate-500">
          {isCustomer
            ? 'Tickets created by Admin for your account'
            : 'Select a ticket to inspect the workflow'}
        </p>

        <div className="relative mt-3">
          <Search className="pointer-events-none absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search ticket ID or message..."
            className="w-full rounded-lg border border-slate-200 bg-slate-50 py-1.5 pl-8 pr-3 text-xs outline-none transition focus:border-indigo-400 focus:bg-white"
          />
        </div>
      </div>

      <div className="flex-1 divide-y divide-slate-100 overflow-y-auto">
        {filtered.length === 0 ? (
          <div className="p-6 text-center text-xs text-slate-400">
            No tickets found.
          </div>
        ) : (
          filtered.map((ticket) => {
            const active = ticket.ticket_id === selectedId;
            return (
              <button
                key={ticket.ticket_id}
                type="button"
                onClick={() => onSelect(ticket.ticket_id)}
                className={`w-full px-4 py-3.5 text-left transition ${
                  active ? 'bg-indigo-50/70' : 'hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-xs font-semibold text-slate-900">
                    {ticket.ticket_id}
                  </span>
                  <StatusBadge status={ticket.status} />
                </div>
                <p className="mt-1.5 line-clamp-2 text-xs text-slate-600">
                  {ticket.message}
                </p>
              </button>
            );
          })
        )}
      </div>
    </aside>
  );
}
