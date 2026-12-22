import { CheckCircle2, Circle, Loader2, Radio } from 'lucide-react';
import type { SSEStageState, UserRole } from '../../../shared/types/ticket';

interface AgentWorkflowMonitorProps {
  stages: SSEStageState[];
  connectionState: 'idle' | 'live' | 'completed';
  progressPercent: number;
  role: UserRole;
}

export function AgentWorkflowMonitor({
  stages,
  connectionState,
  progressPercent,
  role,
}: AgentWorkflowMonitorProps) {
  return (
    <aside className="flex w-80 shrink-0 flex-col border-l border-slate-200 bg-white">
      <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3.5">
        <div>
          <h2 className="text-sm font-semibold text-slate-900">Agent Workflow Monitor</h2>
          <p className="text-[11px] text-slate-500">Live API workflow status</p>
        </div>

        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-medium ${
            connectionState === 'live'
              ? 'bg-emerald-50 text-emerald-700'
              : connectionState === 'completed'
              ? 'bg-indigo-50 text-indigo-700'
              : 'bg-slate-100 text-slate-500'
          }`}
        >
          <Radio
            className={`h-3 w-3 ${connectionState === 'live' ? 'animate-pulse text-emerald-600' : ''}`}
          />
          {connectionState === 'live'
            ? 'Live API'
            : connectionState === 'completed'
            ? 'Synced'
            : 'Idle'}
        </span>
      </div>

      {/* Progress Bar */}
      <div className="border-b border-slate-100 px-4 py-3">
        <div className="mb-1.5 flex items-center justify-between text-xs">
          <span className="font-medium text-slate-600">Pipeline Progress</span>
          <span className="font-semibold text-slate-900">{progressPercent}%</span>
        </div>
        <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-indigo-600 transition-all duration-500"
            style={{ width: `${progressPercent}%` }}
          />
        </div>
      </div>

      {/* 5-Stage Sequential Stepper */}
      <div className="flex-1 space-y-3 overflow-y-auto p-4">
        {stages.map((stage, index) => {
          const isDone = stage.status === 'completed';
          const isRunning = stage.status === 'running';

          return (
            <div
              key={stage.key}
              className={`rounded-xl border p-3 transition ${
                isRunning
                  ? 'border-indigo-200 bg-indigo-50/50'
                  : isDone
                  ? 'border-slate-200 bg-white'
                  : 'border-slate-100 bg-slate-50/60 opacity-70'
              }`}
            >
              <div className="flex items-start gap-2.5">
                <div className="mt-0.5 shrink-0">
                  {isDone ? (
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  ) : isRunning ? (
                    <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
                  ) : (
                    <Circle className="h-4 w-4 text-slate-300" />
                  )}
                </div>

                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-xs font-semibold text-slate-900">
                      {index + 1}. {stage.label}
                    </p>
                    {role !== 'customer' && stage.durationMs && (
                      <span className="text-[10px] font-mono text-slate-400">
                        {stage.durationMs}ms
                      </span>
                    )}
                  </div>
                  <p className="mt-0.5 text-[11px] text-slate-500">{stage.description}</p>

                  {/* Show detailed agent output summary to Admin/Agent; keep clean for Customer */}
                  {role !== 'customer' && stage.meta && (
                    <p className="mt-1.5 rounded bg-slate-100 px-2 py-1 text-[11px] text-slate-700">
                      {stage.meta}
                    </p>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </aside>
  );
}
