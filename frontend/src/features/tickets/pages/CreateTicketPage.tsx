import { useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { PlusCircle, Sparkles } from 'lucide-react';
import { apiClient } from '../../../shared/api/client';
import { useAuth } from '../../auth/AuthContext';

export function CreateTicketPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [customerId, setCustomerId] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: () =>
      apiClient.createTicket({
        ...(user?.role === 'customer' ? {} : { customer_id: customerId.trim() }),
        message: message.trim(),
      }),
    onSuccess: (created) => {
      queryClient.invalidateQueries({ queryKey: ['tickets'] });
      navigate(`/chat?ticket=${encodeURIComponent(created.ticket_id)}`);
    },
    onError: (err) => {
      setError(err instanceof Error ? err.message : 'Failed to create ticket');
    },
  });

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    if (message.trim().length < 5) {
      setError('Customer message must be at least 5 characters.');
      return;
    }
    mutation.mutate();
  }

  return (
    <div className="flex-1 overflow-y-auto bg-slate-50 p-8">
      <div className="mx-auto max-w-2xl">
        <div className="mb-6">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
            {user?.role === 'customer' ? 'Customer • POST /tickets' : 'Staff • POST /tickets'}
          </span>
          <h1 className="mt-2 text-2xl font-semibold text-slate-900">
            Create Support Ticket
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Saves the ticket in PostgreSQL and starts the local Hugging Face + four-agent CrewAI pipeline automatically.
          </p>
        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
        >
          {user?.role !== 'customer' && <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-700">
              Assign to Customer / User ID
            </label>
            <input
              type="text"
              required
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              placeholder="e.g. cust_jane_01"
              className="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm font-mono outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
            <p className="mt-1 text-[11px] text-slate-400">
              Users with the &ldquo;customer&rdquo; role can only view tickets assigned to their user ID.
            </p>
          </div>}

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-700">
              Customer Message
            </label>
            <textarea
              required
              rows={5}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Describe the customer's issue, invoice number, or error..."
              className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          {error && (
            <div className="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2 text-xs text-rose-700">
              {error}
            </div>
          )}

          <div className="flex items-center justify-between border-t border-slate-100 pt-4">
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Sparkles className="h-4 w-4 text-indigo-500" />
              <span>Redirects to the ticket monitor on submit</span>
            </div>

            <button
              type="submit"
              disabled={mutation.isPending}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-700 disabled:opacity-50"
            >
              <PlusCircle className="h-4 w-4" />
              {mutation.isPending ? 'Creating...' : 'Create & Run CrewAI'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
