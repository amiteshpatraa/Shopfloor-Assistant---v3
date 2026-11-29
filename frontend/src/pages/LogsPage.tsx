import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Search } from 'lucide-react';
import { StateView } from '../components/common/StateView';
import { StatusPill } from '../components/common/StatusPill';
import { AppShell } from '../components/layout/AppShell';
import { getRunLogs } from '../services/api';
import type { AgentRole, RunSummary } from '../types';

const AGENT_BADGE_LABEL: Record<AgentRole, string> = {
  supervisor: 'Supervisor',
  data: 'Data analyst',
  knowledge: 'Knowledge',
  verifier: 'Verifier',
  writer: 'Writer',
};

export function LogsPage() {
  const navigate = useNavigate();
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<'all' | 'passed' | 'retried' | 'failed'>('all');
  const [agentFilter, setAgentFilter] = useState<'all' | AgentRole>('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadLogs = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getRunLogs();
      setRuns(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to fetch run logs.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLogs();
  }, []);

  const filteredRuns = useMemo(() => {
    const q = search.trim().toLowerCase();
    return runs.filter((r) => {
      if (statusFilter !== 'all' && r.status !== statusFilter) return false;
      if (agentFilter !== 'all' && !r.agentsUsed.includes(agentFilter)) return false;
      if (
        q &&
        !r.query.toLowerCase().includes(q) &&
        !r.plantFunction.toLowerCase().includes(q) &&
        !r.runId.toLowerCase().includes(q)
      ) {
        return false;
      }
      return true;
    });
  }, [runs, search, statusFilter, agentFilter]);

  return (
    <AppShell>
      <div className="bg-ambient-glow flex h-full flex-col overflow-y-auto px-5 py-6 sm:px-8">
        <header className="flex flex-wrap items-center justify-between gap-3 pl-10 lg:pl-0">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-[22px] font-bold tracking-tight text-[#1c1a22]">Logs</h1>
              <StatusPill variant="compact" onModeChange={loadLogs} />
            </div>
            <p className="mt-0.5 text-[13px] text-[#5f5955]">
              Inspect every assistant run. Click any row to open its Agent mesh trace.
            </p>
          </div>
        </header>

        {/* Search and Filters */}
        <div className="mt-5 flex flex-wrap items-center gap-3">
          <div className="relative min-w-[220px] flex-1">
            <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#5f5955]" />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search query, plant area, or run ID..."
              aria-label="Search run logs"
              className="focus-ring w-full rounded-[14px] border border-[#1c1a22]/8 bg-white py-2.5 pr-4 pl-10 text-[13px] text-[#1c1a22] placeholder-[#5f5955]/75 shadow-sm"
            />
          </div>

          <select
            aria-label="Filter by run status"
            value={statusFilter}
            onChange={(e) =>
              setStatusFilter(e.target.value as 'all' | 'passed' | 'retried' | 'failed')
            }
            className="focus-ring rounded-[14px] border border-[#1c1a22]/8 bg-white px-3.5 py-2.5 text-[13px] font-medium text-[#1c1a22] shadow-sm"
          >
            <option value="all">All statuses</option>
            <option value="passed">Passed</option>
            <option value="retried">Retried (1x loop)</option>
            <option value="failed">Failed</option>
          </select>

          <select
            aria-label="Filter by agent used"
            value={agentFilter}
            onChange={(e) => setAgentFilter(e.target.value as 'all' | AgentRole)}
            className="focus-ring rounded-[14px] border border-[#1c1a22]/8 bg-white px-3.5 py-2.5 text-[13px] font-medium text-[#1c1a22] shadow-sm"
          >
            <option value="all">All agents</option>
            <option value="data">Data analyst</option>
            <option value="knowledge">Knowledge (SOP)</option>
            <option value="verifier">Verifier</option>
          </select>
        </div>

        {/* Table */}
        <div className="mt-5 flex-1">
          {loading && <StateView state="loading" title="Loading run logs" />}

          {!loading && error && (
            <StateView
              state="error"
              title="Could not load run logs"
              description={error}
              onRetry={loadLogs}
            />
          )}

          {!loading && !error && filteredRuns.length === 0 && (
            <StateView
              state="empty"
              title="No matching runs"
              description="Try clearing your search or changing the status/agent filters."
              actionLabel="Reset filters"
              onRetry={() => {
                setSearch('');
                setStatusFilter('all');
                setAgentFilter('all');
              }}
            />
          )}

          {!loading && !error && filteredRuns.length > 0 && (
            <div className="shadow-soft-card rounded-[22px] border border-[#1c1a22]/5 bg-white p-5 sm:p-6">
              <div className="overflow-x-auto">
                <table className="w-full border-collapse text-left">
                  <thead>
                    <tr className="border-b border-[#ece8e4] text-[12px] font-semibold text-[#5f5955]">
                      <th className="py-2.5 pr-4">Time</th>
                      <th className="px-3 py-2.5">Query</th>
                      <th className="px-3 py-2.5">Agents used</th>
                      <th className="px-3 py-2.5 text-right">Duration</th>
                      <th className="px-3 py-2.5 text-right">Status</th>
                      <th className="py-2.5 pl-3 text-right">View</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredRuns.map((run) => (
                      <tr
                        key={run.runId}
                        tabIndex={0}
                        onClick={() => navigate(`/mesh/${run.runId}`)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter' || e.key === ' ') {
                            e.preventDefault();
                            navigate(`/mesh/${run.runId}`);
                          }
                        }}
                        className="focus-ring cursor-pointer border-b border-[#f2eeea] text-[13px] transition last:border-b-0 hover:bg-[#fbf9f8]"
                      >
                        <td className="py-3.5 pr-4 whitespace-nowrap text-[#5f5955]">
                          {run.timestamp}
                        </td>
                        <td className="px-3 py-3.5 font-medium text-[#1c1a22]">
                          {run.query}
                        </td>
                        <td className="px-3 py-3.5">
                          <div className="flex flex-wrap gap-1">
                            {run.agentsUsed.map((ag) => (
                              <span
                                key={ag}
                                className="rounded-full bg-[#f4f1ee] px-2.5 py-0.5 text-[11px] font-medium text-[#5f5955]"
                              >
                                {AGENT_BADGE_LABEL[ag]}
                              </span>
                            ))}
                          </div>
                        </td>
                        <td className="px-3 py-3.5 text-right whitespace-nowrap tabular-nums text-[#5f5955]">
                          {(run.totalDurationMs / 1000).toFixed(1)} s
                        </td>
                        <td className="px-3 py-3.5 text-right">
                          <span
                            className={`inline-block rounded-full px-2.5 py-0.5 text-[11.5px] font-semibold capitalize ${
                              run.status === 'passed'
                                ? 'bg-[#eef0fb] text-[#3f4fb0]'
                                : run.status === 'retried'
                                  ? 'bg-[#faeee7] text-[#a04a1c]'
                                  : 'bg-[#faeee7] text-[#a04a1c]'
                            }`}
                          >
                            {run.status === 'retried' ? 'Passed (1 retry)' : run.status}
                          </span>
                        </td>
                        <td
                          className="py-3.5 pl-3 text-right"
                          onClick={(e) => e.stopPropagation()}
                        >
                          <Link
                            to={`/chat/${run.chatId}`}
                            className="focus-ring rounded-[8px] px-2 py-1 text-[12px] font-semibold text-[#3f4fb0] hover:bg-[#eef0fb]"
                          >
                            Answer
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}

