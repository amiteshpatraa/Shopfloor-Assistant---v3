import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  ArrowUpRight,
  BarChart3,
  Boxes,
  Factory,
  FileCheck2,
  LayoutGrid,
  Package,
  PieChart,
  ShieldCheck,
  Truck,
} from 'lucide-react';
import { PendingQuestion } from '../components/common/PendingQuestion';
import { PromptBox } from '../components/common/PromptBox';
import { StateView } from '../components/common/StateView';
import { StatusPill } from '../components/common/StatusPill';
import { AppShell } from '../components/layout/AppShell';
import { getQuickStartCards, submitQuestion } from '../services/api';
import type { ApiSimulationMode, PlantFunction, QuickStartCard } from '../types';

const FUNCTION_TABS: { label: PlantFunction; icon: typeof LayoutGrid }[] = [
  { label: 'All plant', icon: LayoutGrid },
  { label: 'Production', icon: Factory },
  { label: 'Quality', icon: ShieldCheck },
  { label: 'Inventory', icon: Package },
  { label: 'Shipment', icon: Truck },
];

const CARD_ICONS: Record<QuickStartCard['category'], typeof BarChart3> = {
  PRODUCTION: BarChart3,
  QUALITY: PieChart,
  INVENTORY: Boxes,
  SOP: FileCheck2,
};

function getTimeGreeting(): string {
  const hour = new Date().getHours();
  if (hour < 12) return 'Good morning, Amitesh';
  if (hour < 17) return 'Good afternoon, Amitesh';
  return 'Good evening, Amitesh';
}

export function HomePage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [selectedTab, setSelectedTab] = useState<PlantFunction>('All plant');
  const [cards, setCards] = useState<QuickStartCard[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [asked, setAsked] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [simMode, setSimMode] = useState<ApiSimulationMode>('normal');
  const [resetTrigger, setResetTrigger] = useState<number | undefined>(undefined);

  useEffect(() => {
    let active = true;
    getQuickStartCards().then((list) => {
      if (active) setCards(list);
    });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    const newChatAt = (location.state as { newChatAt?: number } | null)?.newChatAt;
    if (newChatAt) {
      setSelectedTab('All plant');
      setErrorMsg(null);
      setResetTrigger(newChatAt);
    }
  }, [location.state]);

  const handleAsk = async (question: string, fnOverride?: PlantFunction) => {
    setErrorMsg(null);
    setAsked(question);
    setSubmitting(true);
    try {
      const result = await submitQuestion(question, fnOverride ?? selectedTab);
      navigate(`/chat/${result.chat.id}`, {
        state: { animateRunId: result.runId },
      });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Unable to submit query.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppShell>
      <div className="bg-ambient-glow flex h-full flex-col overflow-y-auto px-5 py-6 sm:px-10">
        {/* Top segmented function tabs */}
        <div className="flex justify-center pt-1 pl-10 lg:pl-0">
          <div
            role="tablist"
            aria-label="Plant function filter"
            className="shadow-soft-pill inline-flex flex-wrap items-center justify-center gap-1 rounded-full border border-white/80 bg-white/75 p-1 backdrop-blur-sm"
          >
            {FUNCTION_TABS.map(({ label, icon: Icon }) => {
              const active = selectedTab === label;
              return (
                <button
                  key={label}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => setSelectedTab(label)}
                  className={`focus-ring inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-[12.5px] transition ${
                    active
                      ? 'bg-white font-semibold text-[#1c1a22] shadow-[0_2px_10px_-2px_rgba(28,26,34,0.1)]'
                      : 'font-medium text-[#5f5955] hover:text-[#1c1a22]'
                  }`}
                >
                  <Icon
                    className={`h-3.5 w-3.5 ${
                      active ? 'text-[#3f4fb0]' : 'text-[#5f5955]/80'
                    }`}
                  />
                  <span>{label}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Center hero stack */}
        <div className="mx-auto flex w-full max-w-[840px] flex-1 flex-col items-center justify-center py-8">
          <StatusPill
            variant="shift"
            onModeChange={(nextMode) => {
              setSimMode(nextMode);
              setErrorMsg(null);
            }}
          />

          <h1 className="mt-4 text-center text-[32px] font-bold tracking-[-0.025em] text-[#1c1a22] sm:text-[42px]">
            {getTimeGreeting()}
          </h1>
          <p className="mt-1.5 text-center text-[14.5px] text-[#5f5955]">
            Ask about production, quality, inventory, shipments or any SOP.
          </p>

          <div className="mt-7 w-full">
            <PromptBox
              variant="home"
              disabled={submitting}
              resetTrigger={resetTrigger}
              placeholder="Ask anything about your shopfloor"
              onSubmit={(q) => handleAsk(q)}
            />
          </div>

          {submitting && (
            <div className="mt-5 flex w-full flex-col gap-3">
              <PendingQuestion text={asked} />
              <StateView state="loading" compact title="Agents are working on your question" />
            </div>
          )}

          {errorMsg && (
            <div className="mt-5 w-full">
              <StateView
                state="error"
                compact
                title={`Could not answer: ${asked}`}
                description={errorMsg}
                onRetry={() => setErrorMsg(null)}
                actionLabel="Dismiss"
              />
            </div>
          )}

          {simMode === 'loading' && (
            <div className="mt-6 w-full">
              <StateView state="loading" compact title="Loading quick-start prompts" />
            </div>
          )}

          {simMode === 'empty' && (
            <div className="mt-6 w-full">
              <StateView
                state="empty"
                compact
                title="No quick-start prompts yet"
                description="Type any question about production, quality, inventory, shipments, or SOPs above."
              />
            </div>
          )}

          {simMode !== 'loading' && simMode !== 'empty' && (
            <section aria-labelledby="quick-start-heading" className="mt-8 w-full">
              <h2
                id="quick-start-heading"
                className="mb-2.5 px-0.5 text-[10.5px] font-semibold tracking-[0.08em] text-[#5f5955] uppercase"
              >
                Quick start
              </h2>
              <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
                {cards.map((card) => {
                  const matchesTab =
                    selectedTab === 'All plant' || card.plantFunction === selectedTab;
                  const CardIcon = CARD_ICONS[card.category];
                  return (
                    <button
                      key={card.id}
                      type="button"
                      disabled={submitting}
                      onClick={() => handleAsk(card.question, card.plantFunction)}
                      className={`focus-ring shadow-soft-card group rounded-[18px] border bg-white/95 px-5 py-4 text-left transition hover:-translate-y-0.5 hover:shadow-[0_16px_34px_-10px_rgba(28,26,34,0.1)] disabled:opacity-60 ${
                        matchesTab
                          ? 'border-[#1c1a22]/5 opacity-100'
                          : 'border-[#1c1a22]/4 opacity-60 hover:opacity-100'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-1.5">
                          <CardIcon
                            className={`h-3.5 w-3.5 ${
                              card.categoryTone === 'alert'
                                ? 'text-[#a04a1c]'
                                : 'text-[#3f4fb0]'
                            }`}
                          />
                          <span
                            className={`text-[10.5px] font-semibold tracking-[0.06em] uppercase ${
                              card.categoryTone === 'alert'
                                ? 'text-[#a04a1c]'
                                : 'text-[#3f4fb0]'
                            }`}
                          >
                            {card.category}
                          </span>
                        </div>
                        <ArrowUpRight className="h-3.5 w-3.5 text-[#5f5955]/50 transition group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:text-[#1c1a22]" />
                      </div>
                      <div className="mt-1.5 text-[14.5px] font-bold text-[#1c1a22]">
                        {card.title}
                      </div>
                      <div className="mt-0.5 text-[12.5px] text-[#5f5955]">{card.subtitle}</div>
                    </button>
                  );
                })}
              </div>
            </section>
          )}
        </div>
      </div>
    </AppShell>
  );
}
