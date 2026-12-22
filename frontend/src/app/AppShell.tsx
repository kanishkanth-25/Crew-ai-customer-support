import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Activity,
  Bot,
  ClipboardCheck,
  LogOut,
  MessageSquare,
  PlusCircle,
  Shield,
  User as UserIcon,
} from 'lucide-react';
import { useAuth } from '../features/auth/AuthContext';

export function AppShell() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (!user) return null;

  const isAdmin = user.role === 'admin';
  const canReview = user.role === 'admin' || user.role === 'agent';

  function handleLogout() {
    logout();
    navigate('/login');
  }

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
      isActive
        ? 'bg-indigo-50 text-indigo-700'
        : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
    }`;

  return (
    <div className="flex h-screen w-full overflow-hidden bg-slate-50">
      {/* Left Navigation Rail */}
      <aside className="flex w-64 shrink-0 flex-col border-r border-slate-200 bg-white">
        <div className="flex h-14 items-center gap-2.5 border-b border-slate-200 px-4">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-white">
            <Bot className="h-4 w-4" />
          </div>
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-slate-900">CrewAI Support</p>
            <p className="truncate text-[11px] text-slate-500">
              Live Workspace
            </p>
          </div>
        </div>

        <nav className="flex-1 space-y-1 p-3">
          <p className="px-3 pb-1 pt-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Workspace
          </p>

          <NavLink to="/chat" className={navLinkClass}>
            <MessageSquare className="h-4 w-4" />
            Ticket Chat &amp; Workflow
          </NavLink>

          {/* Admin-only & Agent-only routes are completely hidden from standard users */}
          {(isAdmin || user.role === 'customer') && (
            <>
              <p className="px-3 pb-1 pt-4 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Admin Controls
              </p>
              <NavLink to="/tickets/new" className={navLinkClass}>
                <PlusCircle className="h-4 w-4" />
                {isAdmin ? 'Create Ticket' : 'New Ticket'}
              </NavLink>
            </>
          )}

          {canReview && (
            <NavLink to="/review" className={navLinkClass}>
              <ClipboardCheck className="h-4 w-4" />
              Tickets Review
            </NavLink>
          )}

          {isAdmin && (
            <NavLink to="/observability" className={navLinkClass}>
              <Activity className="h-4 w-4" />
              Internal Flow &amp; RAGAS
            </NavLink>
          )}
        </nav>

        {/* Role & User Footer */}
        <div className="border-t border-slate-200 p-3">
          <div className="mb-2 flex items-center gap-2.5 rounded-lg bg-slate-50 px-3 py-2">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-indigo-100 text-indigo-700">
              {isAdmin ? <Shield className="h-4 w-4" /> : <UserIcon className="h-4 w-4" />}
            </div>
            <div className="min-w-0 flex-1">
              <p className="truncate text-xs font-medium text-slate-900">{user.email}</p>
              <span className="inline-block rounded bg-slate-200 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-700">
                {user.role === 'customer' ? 'User (RBAC)' : user.role}
              </span>
            </div>
          </div>

          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-100 hover:text-slate-900"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex min-w-0 flex-1 flex-col overflow-hidden">
        <Outlet />
      </main>
    </div>
  );
}
