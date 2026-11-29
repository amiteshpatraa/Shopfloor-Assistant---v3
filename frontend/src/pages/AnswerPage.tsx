import { useEffect, useRef, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import { ArrowLeft, PanelRightOpen } from 'lucide-react';
import { AnswerCard } from '../components/answer/AnswerCard';
import { PendingQuestion } from '../components/common/PendingQuestion';
import { PromptBox } from '../components/common/PromptBox';
import { StateView } from '../components/common/StateView';
import { StatusPill } from '../components/common/StatusPill';
import { AppShell } from '../components/layout/AppShell';
import { MeshPanel } from '../components/mesh/MeshPanel';
import { getChatSession, submitQuestion } from '../services/api';
import type { ChatSession } from '../types';

export function AnswerPage() {
  const { id } = useParams<{ id: string }>();
  const location = useLocation();
  const [chat, setChat] = useState<ChatSession | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [sending, setSending] = useState<string | null>(null);
  const [failedSend, setFailedSend] = useState<{ question: string; message: string } | null>(null);
  const [panelOpen, setPanelOpen] = useState(true);
  const [activeRunId, setActiveRunId] = useState<string | null>(null);
  const threadEndRef = useRef<HTMLDivElement | null>(null);

  const loadChat = async () => {
    if (!id) return;
    setLoading(true);
    setError(null);
    setFailedSend(null);
    try {
      const data = await getChatSession(id);
      setChat(data);
      if (data && data.turns.length > 0) {
        const latestRun = data.turns[data.turns.length - 1].runId;
        setActiveRunId(latestRun);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load conversation.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadChat();
  }, [id]);

  useEffect(() => {
    if ((chat?.turns.length ?? 0) > 1 || sending || failedSend) {
      threadEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
    }
  }, [chat?.turns.length, sending, failedSend]);

  const submitting = sending !== null;
  // the question that has no answer yet: being sent, or failed
  const unanswered = sending ?? failedSend?.question;

  const handleFollowUp = async (question: string) => {
    if (!chat) return;
    setSending(question);
    setFailedSend(null);
    try {
      const res = await submitQuestion(question, chat.plantFunction, chat.id);
      setChat({ ...res.chat });
      setActiveRunId(res.runId);
      setPanelOpen(true);
    } catch (err) {
      // keep the conversation on screen and offer to send the same question again
      const message = err instanceof Error ? err.message : 'Failed to send follow-up.';
      setFailedSend({ question, message });
    } finally {
      setSending(null);
    }
  };

  const context = Object.values(chat?.memory?.focus ?? {});

  const animateState = Boolean(
    (location.state as { animateRunId?: string } | null)?.animateRunId,
  );

  return (
    <AppShell hideSidebarOnDesktop>
      <div className="flex h-full flex-col lg:flex-row">
        {/* Left answer conversation pane */}
        <div className="bg-answer-glow flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
          {/* Top bar */}
          <header className="flex items-center justify-between px-5 pt-4 pb-2 sm:px-7">
            <Link
              to="/"
              className="focus-ring shadow-soft-pill inline-flex items-center gap-1.5 rounded-[12px] border border-[#1c1a22]/6 bg-white/95 px-3.5 py-2 text-[13px] font-semibold text-[#1c1a22] transition hover:bg-white"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              <span>Home</span>
            </Link>

            <div className="flex items-center gap-3">
              <StatusPill
                variant="compact"
                onModeChange={() => {
                  loadChat();
                }}
              />
              {!panelOpen && activeRunId && (
                <button
                  type="button"
                  onClick={() => setPanelOpen(true)}
                  className="focus-ring inline-flex items-center gap-1.5 rounded-[11px] border border-[#1c1a22]/8 bg-white px-3 py-1.5 text-[12px] font-semibold text-[#1c1a22] shadow-sm transition hover:bg-[#fbf9f8]"
                >
                  <PanelRightOpen className="h-3.5 w-3.5 text-[#3f4fb0]" />
                  <span>Agent mesh</span>
                </button>
              )}
            </div>
          </header>

          {/* Scrollable conversation thread */}
          <div className="flex-1 overflow-y-auto px-5 py-3 sm:px-7">
            <div className="mx-auto flex w-full max-w-[920px] flex-col gap-5">
              {loading && (
                <StateView
                  state="loading"
                  title="Running agents and verifying sources"
                />
              )}

              {!loading && error && (
                <StateView
                  state="error"
                  title="Could not load answer"
                  description={error}
                  onRetry={loadChat}
                />
              )}

              {!loading && !error && !chat && (
                <StateView
                  state="empty"
                  title="Conversation not found"
                  description="This chat has no messages yet or could not be found."
                  actionLabel="Back to Home"
                  onRetry={() => {
                    window.location.href = '/';
                  }}
                />
              )}

              {!loading &&
                !error &&
                chat?.turns.map((turn) => (
                  <div key={turn.id} className="flex flex-col gap-4">
                    {/* User query bubble right-aligned */}
                    <div className="flex justify-end">
                      <button
                        type="button"
                        onClick={() => {
                          setActiveRunId(turn.runId);
                          setPanelOpen(true);
                        }}
                        title="Inspect this query's agent run"
                        className="focus-ring max-w-[85%] rounded-[15px] bg-[#1c1a35] px-4 py-2.5 text-left text-[13.5px] font-medium text-white shadow-[0_8px_22px_-8px_rgba(28,26,53,0.45)] transition hover:opacity-95"
                      >
                        {turn.question}
                      </button>
                    </div>

                    {/* Structured Answer Card */}
                    <AnswerCard answer={turn.answer} />
                  </div>
                ))}
              {unanswered && <PendingQuestion text={unanswered} />}
              {submitting && (
                <StateView state="loading" compact title="Agents are working on your question" />
              )}
              {failedSend && !submitting && (
                <StateView
                  state="error"
                  compact
                  title="Could not answer"
                  description={failedSend.message}
                  onRetry={() => handleFollowUp(failedSend.question)}
                />
              )}
              <div ref={threadEndRef} />
            </div>
          </div>

          {/* Bottom follow-up bar */}
          <div className="px-5 pt-2 pb-4 sm:px-7 sm:pb-5">
            <div className="mx-auto w-full max-w-[920px]">
              {context.length > 0 && (
                <p className="mb-2 px-1 text-[11.5px] text-[#5f5955]">
                  <span className="font-semibold">Conversation context: </span>
                  {context.join(' · ')}
                </p>
              )}
              <PromptBox
                variant="followup"
                placeholder="Ask a follow-up"
                disabled={submitting || loading}
                onSubmit={handleFollowUp}
              />
            </div>
          </div>
        </div>

        {/* Collapsible Agent Mesh right side panel */}
        {panelOpen && activeRunId && (
          <div className="h-[460px] shrink-0 overflow-hidden border-t border-[#1c1a22]/6 lg:h-full lg:border-t-0">
            <MeshPanel
              runId={activeRunId}
              animate={animateState || (chat?.turns.length ?? 0) > 1}
              onClose={() => setPanelOpen(false)}
            />
          </div>
        )}
      </div>
    </AppShell>
  );
}
