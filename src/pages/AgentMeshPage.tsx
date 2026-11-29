import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowRight, Play } from 'lucide-react';
import { StateView } from '../components/common/StateView';
import { StatusPill } from '../components/common/StatusPill';
import { AppShell } from '../components/layout/AppShell';
import { MeshGraph, type MeshNodeState } from '../components/mesh/MeshGraph';
import { NodeInspector } from '../components/mesh/NodeInspector';
import { getRunLogs, getRunSummary, streamRunEvents } from '../services/api';
import type { AgentEvent, AgentRole, RunSummary } from '../types';

const INITIAL_STATES: Record<AgentRole, MeshNodeState> = {
  supervisor: { status: 'waiting', subtitle: 'Waiting' },
  data: { status: 'waiting', subtitle: 'Waiting' },
  knowledge: { status: 'waiting', subtitle: 'Waiting' },
  verifier: { status: 'waiting', subtitle: 'Waiting' },
  writer: { status: 'waiting', subtitle: 'Waiting' },
};

export function AgentMeshPage() {
  const { runId } = useParams<{ runId: string }>();
  const navigate = useNavigate();

  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [currentRun, setCurrentRun] = useState<RunSummary | null>(null);
  const [eventsSoFar, setEventsSoFar] = useState<AgentEvent[]>([]);
  const [selectedRole, setSelectedRole] = useState<AgentRole>('data');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [replayCount, setReplayCount] = useState(0);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [allRuns, target] = await Promise.all([
        getRunLogs(),
        getRunSummary(runId),
      ]);
      setRuns(allRuns);
      setCurrentRun(target);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load agent run.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [runId]);

  useEffect(() => {
    if (!currentRun) return;
    setEventsSoFar([]);
    const stop = streamRunEvents(
      currentRun.runId,
      (ev) => {
        setEventsSoFar((prev) => [...prev, ev]);
        if (ev.status === 'running' || ev.status === 'failed') {
          setSelectedRole(ev.agent);
        } else if (ev.agent === 'writer' && ev.status === 'done') {
          const usedData = currentRun.events.some(
            (e) => e.agent === 'data' && e.status === 'done',
          );
          setSelectedRole(usedData ? 'data' : 'knowledge');
        }
      },
      () => {},
      360,
    );
    return () => stop();
  }, [currentRun, replayCount]);

  const nodeStates = useMemo(() => {
    const next: Record<AgentRole, MeshNodeState> = { ...INITIAL_STATES };
    for (const ev of eventsSoFar) {
      next[ev.agent] = {
        status: ev.status,
        subtitle: ev.subtitle ?? ev.status,
      };
    }
    return next;
  }, [eventsSoFar]);

  const latestByRole = useMemo(() => {
    const map: Partial<Record<AgentRole, AgentEvent>> = {};
    for (const ev of eventsSoFar) {
      if (ev.reason || ev.toolCall || ev.outputSummary || !map[ev.agent]) {
        map[ev.agent] = ev;
      }
    }
    return map;
  }, [eventsSoFar]);

  const hasRetryLoop = useMemo(
    () => eventsSoFar.some((ev) => ev.status === 'failed' || ev.isRetry),
    [eventsSoFar],
  );

  return (
    <AppShell>
      <div className="bg-ambient-glow flex h-full flex-col overflow-y-auto px-5 py-6 sm:px-8">
        {/* Header */}
        <header className="flex flex-wrap items-center justify-between gap-3 pl-10 lg:pl-0">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-[22px] font-bold tracking-tight text-[#1c1a22]">
                Agent mesh
              </h1>
              <StatusPill variant="compact" onModeChange={loadData} />
            </div>
            <p className="mt-0.5 text-[13px] text-[#5f5955]">
              Click any node to inspect its input, routing reason, tool call, output, time, and tokens.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {runs.length > 0 && (
              <select
                aria-label="Select run to inspect"
                value={currentRun?.runId ?? ''}
                onChange={(e) => navigate(`/mesh/${e.target.value}`)}
                className="focus-ring rounded-[12px] border border-[#1c1a22]/10 bg-white px-3 py-2 text-[12.5px] font-medium text-[#1c1a22] shadow-sm"
              >
                {runs.map((r) => (
                  <option key={r.runId} value={r.runId}>
                    {r.query.slice(0, 44)}
                    {r.query.length > 44 ? '…' : ''}
                  </option>
                ))}
              </select>
            )}

            <button
              type="button"
              onClick={() => setReplayCount((c) => c + 1)}
              className="focus-ring inline-flex items-center gap-1.5 rounded-[12px] bg-[#1c1a35] px-3.5 py-2 text-[12.5px] font-semibold text-white transition hover:opacity-95"
            >
              <Play className="h-3.5 w-3.5" />
              <span>Replay run</span>
            </button>

            {currentRun && (
              <Link
                to={`/chat/${currentRun.chatId}`}
                className="focus-ring inline-flex items-center gap-1.5 rounded-[12px] border border-[#1c1a22]/8 bg-white px-3.5 py-2 text-[12.5px] font-semibold text-[#1c1a22] shadow-sm hover:bg-[#fbf9f8]"
              >
                <span>Open answer</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            )}
          </div>
        </header>

        <div className="mt-5 flex-1">
          {loading && <StateView state="loading" title="Loading agent graph" />}

          {!loading && error && (
            <StateView
              state="error"
              title="Could not load Agent mesh"
              description={error}
              onRetry={loadData}
            />
          )}

          {!loading && !error && !currentRun && (
            <StateView
              state="empty"
              title="No agent runs recorded"
              description="Ask a question on the Home screen to watch the Supervisor, Data Analyst, Knowledge, Verifier, and Writer agents execute."
            />
          )}

          {!loading && !error && currentRun && (
            <div className="grid grid-cols-1 gap-5 xl:grid-cols-12">
              {/* Graph Canvas */}
              <section className="shadow-soft-card rounded-[22px] border border-[#1c1a22]/6 bg-white p-4 xl:col-span-7">
                <div className="mb-2 flex items-center justify-between px-2">
                  <div className="text-[13px] font-semibold text-[#1c1a22]">
                    {currentRun.query}
                  </div>
                  <span className="rounded-full bg-[#eef0fb] px-2.5 py-0.5 text-[11px] font-semibold text-[#3f4fb0]">
                    {(currentRun.totalDurationMs / 1000).toFixed(1)} s total
                  </span>
                </div>

                <MeshGraph
                  nodeStates={nodeStates}
                  selectedRole={selectedRole}
                  onSelectRole={setSelectedRole}
                  hasRetryLoop={hasRetryLoop}
                  fullPage
                />
              </section>

              {/* Inspector + Metrics */}
              <section className="flex flex-col gap-4 xl:col-span-5">
                <NodeInspector
                  role={selectedRole}
                  event={latestByRole[selectedRole]}
                  fullPage
                />

                <div className="grid grid-cols-3 gap-3">
                  <div className="shadow-soft-card rounded-[16px] border border-[#1c1a22]/5 bg-white px-4 py-3 text-center">
                    <div className="text-[20px] font-bold text-[#1c1a22]">
                      {currentRun.llmCalls}
                    </div>
                    <div className="text-[11.5px] text-[#5f5955]">LLM calls</div>
                  </div>
                  <div className="shadow-soft-card rounded-[16px] border border-[#1c1a22]/5 bg-white px-4 py-3 text-center">
                    <div className="text-[20px] font-bold text-[#1c1a22]">
                      {(currentRun.tokens / 1000).toFixed(1)}k
                    </div>
                    <div className="text-[11.5px] text-[#5f5955]">Tokens</div>
                  </div>
                  <div className="shadow-soft-card rounded-[16px] border border-[#1c1a22]/5 bg-white px-4 py-3 text-center">
                    <div className="text-[20px] font-bold text-[#3f4fb0]">
                      {currentRun.groundedPct}%
                    </div>
                    <div className="text-[11.5px] text-[#5f5955]">Grounded</div>
                  </div>
                </div>

                {/* Live event timeline */}
                <div className="shadow-soft-card rounded-[18px] border border-[#1c1a22]/5 bg-white p-4">
                  <div className="text-[11px] font-semibold tracking-wider text-[#5f5955] uppercase">
                    Execution timeline
                  </div>
                  <div className="mt-3 max-h-[220px] space-y-2 overflow-y-auto pr-1">
                    {eventsSoFar.map((ev, idx) => (
                      <button
                        key={`${ev.agent}-${ev.status}-${idx}`}
                        type="button"
                        onClick={() => setSelectedRole(ev.agent)}
                        className={`focus-ring flex w-full items-center justify-between rounded-[11px] border px-3 py-2 text-left text-[12px] transition ${
                          selectedRole === ev.agent
                            ? 'border-[#3f4fb0]/30 bg-[#eef0fb]/45'
                            : 'border-[#1c1a22]/5 bg-[#fbf9f8] hover:bg-[#f4f1ee]'
                        }`}
                      >
                        <span className="font-semibold capitalize text-[#1c1a22]">
                          {ev.agent}
                          {ev.isRetry ? ' (retry)' : ''}
                        </span>
                        <span className="text-[#5f5955]">{ev.subtitle ?? ev.status}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </section>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}

