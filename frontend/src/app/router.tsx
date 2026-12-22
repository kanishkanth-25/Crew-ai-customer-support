import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppShell } from './AppShell';
import { LoginPage } from '../features/auth/LoginPage';
import { RoleGuard } from '../features/auth/RoleGuard';
import { TicketChatPage } from '../features/chat/pages/TicketChatPage';
import { ObservabilityPage } from '../features/observability/pages/ObservabilityPage';
import { ReviewWorkbenchPage } from '../features/review/pages/ReviewWorkbenchPage';
import { CreateTicketPage } from '../features/tickets/pages/CreateTicketPage';

export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />

        {/* Authenticated Routes */}
        <Route element={<RoleGuard allowedRoles={['customer', 'agent', 'admin']} />}>
          <Route element={<AppShell />}>
            <Route path="/chat" element={<TicketChatPage />} />

            {/* Agent + Admin Review Route */}
            <Route element={<RoleGuard allowedRoles={['agent', 'admin']} />}>
              <Route path="/review" element={<ReviewWorkbenchPage />} />
            </Route>

            {/* Ticket creation is available to customers and staff. */}
            <Route element={<RoleGuard allowedRoles={['customer', 'agent', 'admin']} />}>
              <Route path="/tickets/new" element={<CreateTicketPage />} />
            </Route>

            {/* Admin-only RAGAS and internal flow */}
            <Route element={<RoleGuard allowedRoles={['admin']} />}>
              <Route path="/observability" element={<ObservabilityPage />} />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/chat" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
