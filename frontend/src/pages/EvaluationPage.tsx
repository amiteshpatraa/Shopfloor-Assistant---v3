import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CheckCircle2, XCircle } from 'lucide-react';
import { KpiCard } from '../components/common/KpiCard';
import { StateView } from '../components/common/StateView';
import { StatusPill } from '../components/common/StatusPill';
import { AppShell } from '../components/layout/AppShell';
import { getEvaluationData } from '../services/api';
import type { EvaluationCase, EvaluationMetrics } from '../types';

export function EvaluationPage() {
  const navigate = useNavigate();
  const [metrics, setMetrics] = useState<EvaluationMetrics | null>(null);
  const [cases, setCases] = useState<EvaluationCase[]>([]);
  const [filter, setFilter] = useState<'All' | 'Pass' | 'Fail'>('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadEval = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getEvaluationData();
      setMetrics(data.metrics);
      setCases(data.cases);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load evaluation suite.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEval();
  }, []);

  const visibleCases = cases.filter((c) => filter === 'All' || c.status === filter);

  return (
    <AppShell>
      <div className="bg-ambient-glow flex h-full flex-col overflow-y-auto px-5 py-6 sm:px-8">
        <header className="flex flex-wrap items-center justify-between gap-3 pl-10 lg:pl-0">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-[22px] font-bold tracking-tight text-[#1c1a22]">
                Evaluation
              </h1>
              <StatusPill variant="compact" onModeChange={loadEval} />
            </div>
            <p className="mt-0.5 text-[13px] text-[#5f5955]">
              Benchmark quality across routing accuracy, correctness, groundedness, latency, and token cost.
            </p>
          </div>

          <div
            role="tablist"
            aria-label="Filter test cases by status"
            className="shadow-soft-pill inline-flex items-center gap-1 rounded-full border border-white/80 bg-white/80 p-1"
          >
            {(['All', 'Pass', 'Fail'] as const).map((tab) => (
              <button
                key={tab}
                type="button"
                role="tab"
                aria-selected={filter === tab}
                onClick={() => setFilter(tab)}
                className={`focus-ring rounded-full px-3.5 py-1 text-[12px] transition ${
                  filter === tab
                    ? 'bg-[#1c1a35] font-semibold text-white'
                    : 'font-medium text-[#5f5955] hover:text-[#1c1a22]'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>
        </header>

        <div className="mt-5 flex-1 space-y-5">
          {loading && <StateView state="loading" title="Loading evaluation metrics" />}

          {!loading && error && (
            <StateView
              state="error"
              title="Evaluation unavailable"
              description={error}
              onRetry={loadEval}
            />
          )}

          {!loading && !error && cases.length === 0 && (
            <StateView
              state="empty"
              title="No evaluation runs found"
              description="Run the benchmark suite to score routing accuracy, groundedness, and latency."
              onRetry={loadEval}
              actionLabel="Reload"
            />
          )}

          {!loading && !error && metrics && cases.length > 0 && (
            <>
              {/* 5 Summary KPIs */}
              <section
                aria-label="Evaluation summary metrics"
                className="shadow-soft-card grid grid-cols-2 gap-3 rounded-[20px] border border-[#1c1a22]/5 bg-white p-4 sm:grid-cols-3 lg:grid-cols-5"
              >
                <KpiCard
                  label="Routing accuracy"
                  value={`${metrics.routingAccuracy}%`}
                  tone="data"
                />
                <KpiCard
                  label="Answer correctness"
                  value={`${metrics.answerCorrectness}%`}
                  tone="data"
                />
                <KpiCard
                  label="Groundedness"
                  value={`${metrics.groundedness}%`}
                  tone="data"
                />
                <KpiCard label="Avg latency" value={`${metrics.avgLatencySec} s`} />
                <KpiCard
                  label="Tokens / query"
                  value={`${(metrics.tokensPerQuery / 1000).toFixed(1)}k`}
                />
              </section>

              {/* Test cases table */}
              <section className="shadow-soft-card rounded-[22px] border border-[#1c1a22]/5 bg-white p-5 sm:p-6">
                <div className="mb-3 flex items-center justify-between">
                  <h2 className="text-[14px] font-bold text-[#1c1a22]">
                    Test cases ({visibleCases.length})
                  </h2>
                  <span className="text-[12px] text-[#5f5955]">
                    Click a row to open its Agent mesh run
                  </span>
                </div>

                {visibleCases.length === 0 ? (
                  <StateView
                    state="empty"
                    compact
                    title={`No ${filter.toLowerCase()} cases`}
                    description="Switch the filter above to view all benchmark cases."
                  />
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full border-collapse text-left">
                      <thead>
                        <tr className="border-b border-[#ece8e4] text-[12px] font-semibold text-[#5f5955]">
                          <th className="py-2.5 pr-4">Test question</th>
                          <th className="px-3 py-2.5">Expected route</th>
                          <th className="px-3 py-2.5">Actual route</th>
                          <th className="px-3 py-2.5 text-right">Grounded</th>
                          <th className="px-3 py-2.5 text-right">Latency</th>
                          <th className="px-3 py-2.5 text-right">Tokens</th>
                          <th className="py-2.5 pl-3 text-right">Status</th>
                        </tr>
                      </thead>
                      <tbody>
                        {visibleCases.map((item) => (
                          <tr
                            key={item.id}
                            tabIndex={0}
                            onClick={() => navigate(`/mesh/${item.runId}`)}
                            onKeyDown={(e) => {
                              if (e.key === 'Enter' || e.key === ' ') {
                                e.preventDefault();
                                navigate(`/mesh/${item.runId}`);
                              }
                            }}
                            className="focus-ring cursor-pointer border-b border-[#f2eeea] text-[13px] transition last:border-b-0 hover:bg-[#fbf9f8]"
                          >
                            <td className="py-3.5 pr-4 font-medium text-[#1c1a22]">
                              {item.question}
                            </td>
                            <td className="px-3 py-3.5 text-[#5f5955]">{item.expectedRoute}</td>
                            <td className="px-3 py-3.5 text-[#1c1a22]">{item.actualRoute}</td>
                            <td className="px-3 py-3.5 text-right tabular-nums text-[#1c1a22]">
                              {item.groundedness}%
                            </td>
                            <td className="px-3 py-3.5 text-right tabular-nums text-[#5f5955]">
                              {item.latencySec.toFixed(1)} s
                            </td>
                            <td className="px-3 py-3.5 text-right tabular-nums text-[#5f5955]">
                              {(item.tokens / 1000).toFixed(1)}k
                            </td>
                            <td className="py-3.5 pl-3 text-right">
                              {item.status === 'Pass' ? (
                                <span className="inline-flex items-center gap-1 rounded-full bg-[#eef0fb] px-2.5 py-0.5 text-[11.5px] font-semibold text-[#3f4fb0]">
                                  <CheckCircle2 className="h-3 w-3" />
                                  Pass
                                </span>
                              ) : (
                                <span className="inline-flex items-center gap-1 rounded-full bg-[#faeee7] px-2.5 py-0.5 text-[11.5px] font-semibold text-[#a04a1c]">
                                  <XCircle className="h-3 w-3" />
                                  Fail
                                </span>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </section>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}

