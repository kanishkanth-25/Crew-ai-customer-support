import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { apiClient } from '../../../shared/api/client';
import { useAuth } from '../../auth/AuthContext';
import { AgentWorkflowMonitor } from '../components/AgentWorkflowMonitor';
import { ChatThread } from '../components/ChatThread';
import { TicketSidebarList } from '../components/TicketSidebarList';
import { useTicketSSE } from '../hooks/useTicketSSE';

export function TicketChatPage() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const [selectedId, setSelectedId] = useState<string | null>(
    searchParams.get('ticket')
  );

  const { data: tickets = [], isLoading } = useQuery({
    queryKey: ['tickets'],
    queryFn: () => apiClient.listTickets(),
    refetchInterval: 5000,
  });

  useEffect(() => {
    if (!selectedId && tickets.length > 0) {
      setSelectedId(tickets[0].ticket_id);
    }
  }, [tickets, selectedId]);

  const activeTicket = tickets.find((t) => t.ticket_id === selectedId) ?? null;
  const { stages, connectionState, progressPercent } = useTicketSSE(activeTicket);

  function handleSelect(ticketId: string) {
    setSelectedId(ticketId);
    setSearchParams({ ticket: ticketId });
  }

  if (!user) return null;

  if (isLoading) {
    return (
      <div className="flex flex-1 items-center justify-center text-sm text-slate-500">
        Loading tickets...
      </div>
    );
  }

  return (
    <div className="flex h-full min-h-0 flex-1 overflow-hidden">
      <TicketSidebarList
        tickets={tickets}
        selectedId={selectedId}
        onSelect={handleSelect}
        isCustomer={user.role === 'customer'}
      />
      <ChatThread ticket={activeTicket} role={user.role} />
      <AgentWorkflowMonitor
        stages={stages}
        connectionState={connectionState}
        progressPercent={progressPercent}
        role={user.role}
      />
    </div>
  );
}
