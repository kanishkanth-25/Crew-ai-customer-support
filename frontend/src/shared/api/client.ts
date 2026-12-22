import type { AuthUser, Ticket, TicketStatus } from '../types/ticket';

export const API_BASE_URL =
  import.meta.env.VITE_API_URL || 'http://localhost:8000';

const TOKEN_KEY = 'crewai_access_token';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearSession(): void {
  localStorage.removeItem(TOKEN_KEY);
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(init?.headers);
  if (!headers.has('Content-Type') && !(init?.body instanceof FormData) && !(init?.body instanceof URLSearchParams)) {
    headers.set('Content-Type', 'application/json');
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) {
        message = typeof err.detail === 'string' ? err.detail : JSON.stringify(err.detail);
      }
    } catch {
      // ignore json parse errors
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export const apiClient = {
  async login(email: string, password: string): Promise<{ access_token: string; user: AuthUser }> {
    const body = new URLSearchParams();
    body.append('username', email);
    body.append('password', password);

    const data = await apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    });
    localStorage.setItem(TOKEN_KEY, data.access_token);
    return data;
  },

  async register(email: string, password: string): Promise<AuthUser> {
    return apiFetch<AuthUser>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
  },

  async getMe(): Promise<AuthUser> {
    return apiFetch<AuthUser>('/auth/me');
  },

  async listTickets(status?: TicketStatus): Promise<Ticket[]> {
    const qs = status ? `?status=${encodeURIComponent(status)}` : '';
    return apiFetch<Ticket[]>(`/tickets${qs}`);
  },

  async getTicket(ticketId: string): Promise<Ticket> {
    return apiFetch<Ticket>(`/tickets/${encodeURIComponent(ticketId)}`);
  },

  async createTicket(payload: { customer_id?: string; message: string }): Promise<Ticket> {
    const created = await apiFetch<Ticket>('/tickets', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    return created;
  },

  async reviewTicket(
    ticketId: string,
    payload: { action: 'approve' | 'edit' | 'reject'; edited_reply?: string; comment?: string }
  ): Promise<Ticket> {
    return apiFetch<Ticket>(`/tickets/${encodeURIComponent(ticketId)}/review`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  async getTicketTrace(ticketId: string) {
    return apiFetch<{
      ticket_id: string;
      status: TicketStatus;
      workflow_trace: NonNullable<Ticket['result']>['workflow_trace'];
      classification: NonNullable<Ticket['result']>['classification'];
      knowledge_sources: NonNullable<Ticket['result']>['knowledge_sources'];
      qa_notes: string;
      ragas?: NonNullable<Ticket['result']>['ragas'];
    }>(`/tickets/${encodeURIComponent(ticketId)}/trace`);
  },
};
