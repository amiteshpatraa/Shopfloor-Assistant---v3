import type { AgentEvent, AgentRole } from '../../types';

const ROLE_LABELS: Record<AgentRole, string> = {
  supervisor: 'SUPERVISOR',
  data: 'DATA ANALYST',
  knowledge: 'KNOWLEDGE',
  verifier: 'VERIFIER',
  writer: 'WRITER',
};

type NodeInspectorProps = {
  role: AgentRole;
  event?: AgentEvent;
  fullPage?: boolean;
};

export function NodeInspector({ role, event, fullPage = false }: NodeInspectorProps) {
  const title = ROLE_LABELS[role];
  const isAlert = role === 'supervisor' || event?.status === 'failed';

  return (
    <div className="rounded-[16px] border border-[#1c1a22]/8 bg-white p-4 shadow-[0_6px_20px_-8px_rgba(28,26,34,0.08)]">
      <div className="flex items-center justify-between gap-2">
        <div
          className={`text-[10.5px] font-bold tracking-[0.07em] uppercase ${
            isAlert ? 'text-[#a04a1c]' : 'text-[#3f4fb0]'
          }`}
        >
          {title} · REASON
        </div>
        {fullPage && event?.durationMs !== undefined && (
          <span className="text-[11px] font-medium text-[#5f5955]">
            {(event.durationMs / 1000).toFixed(1)} s · {event.tokens ?? 0} tok
          </span>
        )}
      </div>

      <p className="mt-1.5 text-[12.5px] leading-relaxed text-[#1c1a22]">
        {event?.reason ?? 'Waiting for this agent step to run.'}
      </p>

      {event?.toolCall && (
        <pre className="mt-3 overflow-x-auto rounded-[12px] bg-[#1c1a35] px-3.5 py-3 font-mono text-[11.5px] leading-relaxed text-white">
          <code>{event.toolCall}</code>
        </pre>
      )}

      {fullPage && event?.inputSummary && (
        <div className="mt-3 rounded-[10px] bg-[#fbf9f8] px-3 py-2 text-[12px]">
          <span className="font-semibold text-[#5f5955]">Input: </span>
          <span className="text-[#1c1a22]">{event.inputSummary}</span>
        </div>
      )}

      {fullPage && event?.outputSummary && (
        <div className="mt-2 rounded-[10px] bg-[#eef0fb]/60 px-3 py-2 text-[12px]">
          <span className="font-semibold text-[#3f4fb0]">Output: </span>
          <span className="text-[#1c1a22]">{event.outputSummary}</span>
        </div>
      )}
    </div>
  );
}

