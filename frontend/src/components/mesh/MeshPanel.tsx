import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  CheckCircle2,
  Maximize2,
  RotateCcw,
  ScrollText,
  Workflow,
  X,
} from 'lucide-react';
import { getRunSummary, streamRunEvents } from '../../services/api';
import type { AgentEvent, AgentRole, RunSummary } from '../../types';
import { AGENTS, focusRole, graphShape, nodeStatesFrom } from './agents';
import { MeshGraph } from './MeshGraph';
import { NodeInspector } from './NodeInspector';

type MeshPanelProps = {
  runId: string;
  animate?: boolean;
  onClose?: () => void;
};

type PanelTab = 'graph' | 'logs' | 'evaluation';

export function MeshPanel({ runId, animate = true, onClose }: MeshPanelProps) {
  const [tab, setTab] = useState<PanelTab>('graph');
  const [runSummary, setRunSummary] = useState<RunSummary | null>(null);
  const [eventsSoFar, setEventsSoFar] = useState<AgentEvent[]>([]);
  const [selectedRole, setSelectedRole] = useState<AgentRole>('data');
  const [replayKey, setReplayKey] = useState(0);

  useEffect(() => {
    let active = true;
    getRunSummary(runId)
      .then((summary) => {
        if (active) setRunSummary(summary);
      })
      .catch(() => {
        if (active) setRunSummary(null);
      });
    return () => {
      active = false;
    };
  }, [runId]);

  useEffect(() => {
    if (!runSummary) return;

    if (!animate && replayKey === 0) {
      setEventsSoFar(runSummary.events);
      setSelectedRole(focusRole(runSummary.events));
      return;
    }

    setEventsSoFar([]);
    const stop = streamRunEvents(
      runId,
      (ev) => {
        setEventsSoFar((prev) => [...prev, ev]);
        if (ev.status === 'running' || ev.status === 'failed') {
          setSelectedRole(ev.agent);
        } else if (ev.agent === 'writer' && ev.status === 'done') {
          setSelectedRole(focusRole(runSummary.events));
        } else if (ev.agent === 'assistant') {
          setSelectedRole('assistant');
        }
      },
      () => {},
      320,
    );

    return () => stop();
  }, [runId, runSummary, animate, replayKey]);

  const nodeStates = useMemo(() => nodeStatesFrom(eventsSoFar), [eventsSoFar]);

  const latestByRole = useMemo(() => {
    const map: Partial<Record<AgentRole, AgentEvent>> = {};
    for (const ev of eventsSoFar) {
      if (ev.reason || ev.toolCall || !map[ev.agent]) {
        map[ev.agent] = ev;
      }
    }
    return map;
  }, [eventsSoFar]);

  const hasRetryLoop = useMemo(
    () => eventsSoFar.some((ev) => ev.isRetry),
    [eventsSoFar],
  );

  const durationLabel = runSummary
    ? `Run ${(runSummary.totalDurationMs / 1000).toFixed(1)} s`
    : 'Run –';

  return (
    <aside
      aria-label="Agent mesh side panel"
      className="flex h-full w-full flex-col border-l border-[#1c1a22]/6 bg-[#fdfcfb] lg:w-[375px] xl:w-[400px]"
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 pt-5 pb-3">
        <div className="flex items-center gap-2">
          <h2 className="text-[16px] font-bold text-[#1c1a22]">Agent mesh</h2>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-[12px] font-medium text-[#5f5955]">{durationLabel}</span>
          <button
            type="button"
            onClick={() => setReplayKey((k) => k + 1)}
            title="Replay agent run animation"
            aria-label="Replay agent run animation"
            className="focus-ring rounded-[8px] p-1 text-[#5f5955] transition hover:bg-[#1c1a22]/6 hover:text-[#1c1a22]"
          >
            <RotateCcw className="h-3.5 w-3.5" />
          </button>
          <Link
            to={`/mesh/${runId}`}
            title="Open full-page Agent mesh"
            aria-label="Open full-page Agent mesh"
            className="focus-ring rounded-[8px] p-1 text-[#5f5955] transition hover:bg-[#1c1a22]/6 hover:text-[#1c1a22]"
          >
            <Maximize2 className="h-3.5 w-3.5" />
          </Link>
          {onClose && (
            <button
              type="button"
              onClick={onClose}
              aria-label="Close agent mesh panel"
              className="focus-ring rounded-[8px] p-1 text-[#5f5955] transition hover:bg-[#1c1a22]/6 hover:text-[#1c1a22]"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>
      </div>

      {/* Segmented tabs */}
      <div className="flex items-center gap-2 px-5 pb-2">
        {(
          [
            { id: 'graph', label: 'Graph', icon: Workflow },
            { id: 'logs', label: 'Logs', icon: ScrollText },
            { id: 'evaluation', label: 'Evaluation', icon: CheckCircle2 },
          ] as const
        ).map((item) => {
          const active = tab === item.id;
          const TabIcon = item.icon;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => setTab(item.id)}
              className={`focus-ring inline-flex items-center gap-1.5 rounded-full px-3.5 py-1 text-[12px] transition ${
                active
                  ? 'bg-[#1c1a35] font-semibold text-white'
                  : 'font-medium text-[#5f5955] hover:bg-[#1c1a22]/5 hover:text-[#1c1a22]'
              }`}
            >
              <TabIcon className="h-3.5 w-3.5" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab content */}
      <div className="flex-1 overflow-y-auto px-5 pb-5">
        {tab === 'graph' && (
          <div className="flex flex-col gap-3">
            <MeshGraph
              shape={graphShape(runSummary?.events ?? [])}
              nodeStates={nodeStates}
              selectedRole={selectedRole}
              onSelectRole={setSelectedRole}
              hasRetryLoop={hasRetryLoop}
            />

            <NodeInspector role={selectedRole} event={latestByRole[selectedRole]} />

            {/* Bottom 3 metric tiles matching design/answer.png */}
            <div className="grid grid-cols-3 gap-2.5 pt-1">
              <div className="rounded-[14px] border border-[#1c1a22]/6 bg-[#faf8f6] px-3 py-2.5 text-center">
                <div className="text-[16px] font-bold text-[#1c1a22]">
                  {runSummary?.llmCalls ?? '–'}
                </div>
                <div className="text-[11px] text-[#5f5955]">LLM calls</div>
              </div>
              <div className="rounded-[14px] border border-[#1c1a22]/6 bg-[#faf8f6] px-3 py-2.5 text-center">
                <div className="text-[16px] font-bold text-[#1c1a22]">
                  {runSummary ? `${(runSummary.tokens / 1000).toFixed(1)}k` : '–'}
                </div>
                <div className="text-[11px] text-[#5f5955]">Tokens</div>
              </div>
              <div className="rounded-[14px] border border-[#1c1a22]/6 bg-[#faf8f6] px-3 py-2.5 text-center">
                <div className="text-[16px] font-bold text-[#1c1a22]">
                  {runSummary ? `${runSummary.groundedPct}%` : '–'}
                </div>
                <div className="text-[11px] text-[#5f5955]">Grounded</div>
              </div>
            </div>
          </div>
        )}

        {tab === 'logs' && (
          <div className="mt-2 space-y-2.5">
            {eventsSoFar.map((ev, idx) => (
              <div
                key={`${ev.agent}-${ev.status}-${idx}`}
                className="rounded-[14px] border border-[#1c1a22]/6 bg-white p-3"
              >
                <div className="flex items-center justify-between text-[12px]">
                  <span className="font-semibold text-[#1c1a22]">{AGENTS[ev.agent].label}</span>
                  <span
                    className={`rounded-full px-2 py-0.5 text-[10.5px] font-semibold ${
                      ev.status === 'done'
                        ? 'bg-[#eef0fb] text-[#3f4fb0]'
                        : ev.status === 'failed'
                          ? 'bg-[#faeee7] text-[#a04a1c]'
                          : 'bg-[#f4f1ee] text-[#5f5955]'
                    }`}
                  >
                    {ev.status}
                  </span>
                </div>
                {ev.reason && (
                  <p className="mt-1 text-[11.5px] leading-snug text-[#5f5955]">{ev.reason}</p>
                )}
              </div>
            ))}
            <Link
              to="/logs"
              className="focus-ring mt-2 block text-center text-[12px] font-semibold text-[#3f4fb0] hover:underline"
            >
              View all run logs →
            </Link>
          </div>
        )}

        {tab === 'evaluation' && (
          <div className="mt-2 space-y-3">
            <div className="rounded-[16px] border border-[#1c1a22]/6 bg-white p-4">
              <div className="text-[11px] font-semibold tracking-wider text-[#5f5955] uppercase">
                Run evaluation
              </div>
              <div className="mt-3 space-y-2.5 text-[13px]">
                <div className="flex items-center justify-between">
                  <span className="text-[#5f5955]">Groundedness</span>
                  <span className="font-semibold text-[#3f4fb0]">
                    {runSummary ? `${runSummary.groundedPct}%` : '–'}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-[#5f5955]">Verifier checks</span>
                  <span className="font-semibold capitalize text-[#1c1a22]">
                    {runSummary?.status ?? '–'}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-[#5f5955]">Total latency</span>
                  <span className="font-semibold text-[#1c1a22]">
                    {runSummary ? `${(runSummary.totalDurationMs / 1000).toFixed(1)} s` : '–'}
                  </span>
                </div>
              </div>
            </div>
            <Link
              to="/evaluation"
              className="focus-ring block text-center text-[12px] font-semibold text-[#3f4fb0] hover:underline"
            >
              Open full evaluation suite →
            </Link>
          </div>
        )}
      </div>
    </aside>
  );
}

