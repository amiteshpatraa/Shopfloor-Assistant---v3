import { useEffect, useMemo, useState } from 'react';
import { Database, FileText } from 'lucide-react';
import { StateView } from '../components/common/StateView';
import { StatusPill } from '../components/common/StatusPill';
import { AppShell } from '../components/layout/AppShell';
import { getDataSources } from '../services/api';
import type { DataSourceItem } from '../types';

export function SourcesPage() {
  const [sources, setSources] = useState<DataSourceItem[]>([]);
  const [kindFilter, setKindFilter] = useState<'All' | 'SQL Table' | 'SOP Document'>('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadSources = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getDataSources();
      setSources(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load data sources.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSources();
  }, []);

  const visibleSources = useMemo(
    () => sources.filter((s) => kindFilter === 'All' || s.kind === kindFilter),
    [sources, kindFilter],
  );

  return (
    <AppShell>
      <div className="bg-ambient-glow flex h-full flex-col overflow-y-auto px-5 py-6 sm:px-8">
        <header className="flex flex-wrap items-center justify-between gap-3 pl-10 lg:pl-0">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-[22px] font-bold tracking-tight text-[#1c1a22]">
                Data sources
              </h1>
              <StatusPill variant="compact" onModeChange={loadSources} />
            </div>
            <p className="mt-0.5 text-[13px] text-[#5f5955]">
              Mock plant SQL tables and indexed SOP files available to the Data analyst and Knowledge agents.
            </p>
          </div>

          <div
            role="tablist"
            aria-label="Filter data sources by type"
            className="shadow-soft-pill inline-flex items-center gap-1 rounded-full border border-white/80 bg-white/80 p-1"
          >
            {(['All', 'SQL Table', 'SOP Document'] as const).map((tab) => (
              <button
                key={tab}
                type="button"
                role="tab"
                aria-selected={kindFilter === tab}
                onClick={() => setKindFilter(tab)}
                className={`focus-ring rounded-full px-3.5 py-1 text-[12px] transition ${
                  kindFilter === tab
                    ? 'bg-[#1c1a35] font-semibold text-white'
                    : 'font-medium text-[#5f5955] hover:text-[#1c1a22]'
                }`}
              >
                {tab === 'All' ? 'All sources' : `${tab}s`}
              </button>
            ))}
          </div>
        </header>

        <div className="mt-5 flex-1">
          {loading && <StateView state="loading" title="Loading plant data sources" />}

          {!loading && error && (
            <StateView
              state="error"
              title="Could not load data sources"
              description={error}
              onRetry={loadSources}
            />
          )}

          {!loading && !error && visibleSources.length === 0 && (
            <StateView
              state="empty"
              title="No data sources connected"
              description="No mock plant tables or SOP documents matched this filter."
              onRetry={loadSources}
              actionLabel="Reload"
            />
          )}

          {!loading && !error && visibleSources.length > 0 && (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {visibleSources.map((src) => {
                const isSql = src.kind === 'SQL Table';
                return (
                  <article
                    key={src.id}
                    className="shadow-soft-card flex flex-col justify-between rounded-[20px] border border-[#1c1a22]/5 bg-white p-5"
                  >
                    <div>
                      <div className="flex items-start justify-between gap-3">
                        <div className="flex items-center gap-3">
                          <div
                            className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-[12px] ${
                              isSql
                                ? 'bg-[#eef0fb] text-[#3f4fb0]'
                                : 'bg-[#faeee7] text-[#a04a1c]'
                            }`}
                          >
                            {isSql ? (
                              <Database className="h-4.5 w-4.5" />
                            ) : (
                              <FileText className="h-4.5 w-4.5" />
                            )}
                          </div>
                          <div>
                            <h2 className="text-[14.5px] font-bold text-[#1c1a22]">
                              {src.name}
                            </h2>
                            <div className="text-[12px] text-[#5f5955]">
                              {src.kind} · {src.domain}
                            </div>
                          </div>
                        </div>

                        <span className="rounded-full bg-[#eef0fb] px-2.5 py-0.5 text-[11px] font-semibold text-[#3f4fb0]">
                          {src.status}
                        </span>
                      </div>

                      <p className="mt-3 text-[13px] leading-relaxed text-[#5f5955]">
                        {src.description}
                      </p>
                    </div>

                    <div className="mt-4 flex items-center justify-between border-t border-[#f2eeea] pt-3 text-[11.5px] text-[#5f5955]">
                      <span className="font-medium text-[#1c1a22]">{src.recordsOrPages}</span>
                      <span>{src.lastUpdated}</span>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}

