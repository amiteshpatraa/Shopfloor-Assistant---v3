import { AGENT_RUN_EVENTS } from '../mocks/agentRuns';
import { SAMPLE_ANSWERS, QUICK_START_CARDS } from '../mocks/answers';
import { INITIAL_CHATS, SIDEBAR_RECENT_IDS } from '../mocks/chats';
import { EVALUATION_CASES, EVALUATION_METRICS } from '../mocks/evaluation';
import { RUN_LOGS } from '../mocks/logs';
import { DATA_SOURCES } from '../mocks/sources';
import type {
  AgentEvent,
  Answer,
  ApiSimulationMode,
  ChatSession,
  DataSourceItem,
  EvaluationCase,
  EvaluationMetrics,
  PlantFunction,
  QuickStartCard,
  RunSummary,
} from '../types';

/**
 * Single data gateway for the entire frontend.
 * When the FastAPI / LangGraph backend is ready, only this file needs to be updated.
 */

let chatStore: ChatSession[] = structuredClone(INITIAL_CHATS);
let runStore: RunSummary[] = structuredClone(RUN_LOGS);
let simulationMode: ApiSimulationMode = 'normal';

const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export function getSimulationMode(): ApiSimulationMode {
  return simulationMode;
}

export function setSimulationMode(mode: ApiSimulationMode): void {
  simulationMode = mode;
}

async function checkSimulation(): Promise<'empty' | 'ok'> {
  if (simulationMode === 'loading') {
    await delay(1400);
  } else {
    await delay(180);
  }
  if (simulationMode === 'error') {
    throw new Error('Unable to reach mock shopfloor service. Please retry.');
  }
  if (simulationMode === 'empty') {
    return 'empty';
  }
  return 'ok';
}

export async function getQuickStartCards(): Promise<QuickStartCard[]> {
  return QUICK_START_CARDS;
}

export async function getRecentChats(): Promise<ChatSession[]> {
  const mode = await checkSimulation();
  if (mode === 'empty') return [];
  const byId = new Map(chatStore.map((c) => [c.id, c]));
  const recent = SIDEBAR_RECENT_IDS.map((id) => byId.get(id)).filter(
    (c): c is ChatSession => Boolean(c),
  );
  const custom = chatStore.filter(
    (c) =>
      !INITIAL_CHATS.some((init) => init.id === c.id) &&
      !SIDEBAR_RECENT_IDS.includes(c.id),
  );
  return [...custom, ...recent].slice(0, 5);
}

export async function getChatSession(chatId: string): Promise<ChatSession | null> {
  const mode = await checkSimulation();
  if (mode === 'empty') return null;
  return chatStore.find((c) => c.id === chatId) ?? null;
}

function matchPromptToTemplate(question: string, plantFunction: PlantFunction): string {
  const q = question.toLowerCase();
  if (q.includes('changeover') || q.includes('sop') || q.includes('safety check') || q.includes('loto')) {
    return 'run-sop-changeover';
  }
  if (q.includes('rejection') || q.includes('pareto') || q.includes('defect') || q.includes('scrap') || plantFunction === 'Quality') {
    return 'run-quality-pareto';
  }
  if (q.includes('safety stock') || q.includes('inventory') || q.includes('shortage') || q.includes('part') || plantFunction === 'Inventory') {
    return 'run-inventory-stock';
  }
  if (q.includes('shipment') || q.includes('dispatch') || q.includes('otif') || plantFunction === 'Shipment') {
    return 'run-shipment-status';
  }
  if (q.includes('unplanned') || q.includes('why') && q.includes('line 2')) {
    return 'run-followup-line2';
  }
  if (q.includes('downtime')) {
    return 'run-line2-downtime';
  }
  return 'run-prod-today';
}

export async function submitQuestion(
  question: string,
  plantFunction: PlantFunction = 'All plant',
  existingChatId?: string,
): Promise<{ chat: ChatSession; runId: string; isPresetSample: boolean }> {
  if (simulationMode === 'error') {
    await delay(250);
    throw new Error('Query failed while contacting the mock agent orchestrator.');
  }

  // Match exact quick-start cards to existing preset chats so URLs stay clean
  if (!existingChatId) {
    const exactCard = QUICK_START_CARDS.find(
      (c) => c.question.toLowerCase() === question.trim().toLowerCase(),
    );
    if (exactCard) {
      const existing = chatStore.find((c) => c.id === exactCard.chatId);
      if (existing) {
        return {
          chat: existing,
          runId: existing.turns[0].runId,
          isPresetSample: true,
        };
      }
    }
  }

  const templateRunId = matchPromptToTemplate(question, plantFunction);
  const templateAnswer: Answer = structuredClone(SAMPLE_ANSWERS[templateRunId]);
  const newRunId = `run-${Date.now()}`;
  const templateEvents = structuredClone(AGENT_RUN_EVENTS[templateRunId]).map((ev) => ({
    ...ev,
    runId: newRunId,
  }));

  const baseRun = RUN_LOGS.find((r) => r.runId === templateRunId) ?? RUN_LOGS[0];
  const chatId = existingChatId ?? `chat-${Date.now()}`;

  const newTurn = {
    id: `turn-${Date.now()}`,
    question: question.trim(),
    runId: newRunId,
    answer: templateAnswer,
    timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
  };

  let targetChat = chatStore.find((c) => c.id === chatId);
  if (targetChat) {
    targetChat.turns = [...targetChat.turns, newTurn];
  } else {
    targetChat = {
      id: chatId,
      title: question.trim().slice(0, 32) + (question.trim().length > 32 ? '…' : ''),
      subtitle: `${plantFunction} · Just now`,
      plantFunction,
      turns: [newTurn],
    };
    chatStore = [targetChat, ...chatStore];
  }

  const newRunSummary: RunSummary = {
    ...structuredClone(baseRun),
    runId: newRunId,
    chatId,
    timestamp: 'Just now',
    query: question.trim(),
    plantFunction,
    events: templateEvents,
  };
  runStore = [newRunSummary, ...runStore];

  return { chat: targetChat, runId: newRunId, isPresetSample: false };
}

export async function getRunSummary(runId?: string): Promise<RunSummary | null> {
  const mode = await checkSimulation();
  if (mode === 'empty') return null;
  if (!runId) return runStore[0] ?? null;
  return runStore.find((r) => r.runId === runId) ?? runStore[0] ?? null;
}

/**
 * Streams AgentEvent objects one by one to drive the animated React Flow graph.
 */
export function streamRunEvents(
  runId: string,
  onEvent: (event: AgentEvent, index: number, total: number) => void,
  onComplete: () => void,
  stepDelayMs = 420,
): () => void {
  const run = runStore.find((r) => r.runId === runId);
  const events = run?.events ?? AGENT_RUN_EVENTS['run-prod-today'];

  let cancelled = false;
  const timers: number[] = [];

  events.forEach((ev, idx) => {
    const t = window.setTimeout(() => {
      if (cancelled) return;
      onEvent(ev, idx, events.length);
      if (idx === events.length - 1) {
        onComplete();
      }
    }, idx * stepDelayMs);
    timers.push(t);
  });

  return () => {
    cancelled = true;
    timers.forEach((t) => window.clearTimeout(t));
  };
}

export async function getEvaluationData(): Promise<{
  metrics: EvaluationMetrics;
  cases: EvaluationCase[];
}> {
  const mode = await checkSimulation();
  if (mode === 'empty') {
    return {
      metrics: {
        routingAccuracy: 0,
        answerCorrectness: 0,
        groundedness: 0,
        avgLatencySec: 0,
        tokensPerQuery: 0,
      },
      cases: [],
    };
  }
  return {
    metrics: EVALUATION_METRICS,
    cases: EVALUATION_CASES,
  };
}

export async function getRunLogs(): Promise<RunSummary[]> {
  const mode = await checkSimulation();
  if (mode === 'empty') return [];
  return runStore;
}

export async function getDataSources(): Promise<DataSourceItem[]> {
  const mode = await checkSimulation();
  if (mode === 'empty') return [];
  return DATA_SOURCES;
}

