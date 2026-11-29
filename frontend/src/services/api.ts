import { QUICK_START_CARDS } from '../data/quickStart';
import type {
  AgentEvent,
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
 * Talks to the FastAPI backend in /backend through the Vite `/api` proxy.
 */

let simulationMode: ApiSimulationMode = 'normal';

const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export function getSimulationMode(): ApiSimulationMode {
  return simulationMode;
}

export function setSimulationMode(mode: ApiSimulationMode): void {
  simulationMode = mode;
}

/** Lets the "Demo data" menu preview the loading, empty and error states. */
async function checkSimulation(): Promise<'empty' | 'ok'> {
  if (simulationMode === 'loading') await delay(1400);
  if (simulationMode === 'error') {
    throw new Error('Preview of the error state. Choose "Normal data" to continue.');
  }
  return simulationMode === 'empty' ? 'empty' : 'ok';
}

/** Returns null on 404 and throws a readable message on every other failure. */
async function request<T>(path: string, body?: unknown): Promise<T | null> {
  const response = await fetch(
    `/api${path}`,
    body
      ? {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body),
        }
      : undefined,
  );
  if (response.status === 404) return null;
  if (!response.ok) {
    const detail = await response
      .json()
      .then((data) => data.detail)
      .catch(() => null);
    throw new Error(
      typeof detail === 'string'
        ? detail
        : 'The backend did not respond. Check that it is running on port 8000.',
    );
  }
  return (await response.json()) as T;
}

export async function getQuickStartCards(): Promise<QuickStartCard[]> {
  return QUICK_START_CARDS;
}

export async function getRecentChats(): Promise<ChatSession[]> {
  if ((await checkSimulation()) === 'empty') return [];
  return (await request<ChatSession[]>('/chats')) ?? [];
}

export async function getChatSession(chatId: string): Promise<ChatSession | null> {
  if ((await checkSimulation()) === 'empty') return null;
  return request<ChatSession>(`/chats/${encodeURIComponent(chatId)}`);
}

export async function submitQuestion(
  question: string,
  plantFunction: PlantFunction = 'All plant',
  existingChatId?: string,
): Promise<{ chat: ChatSession; runId: string; isPresetSample: boolean }> {
  await checkSimulation();
  const result = await request<{ chat: ChatSession; runId: string; isPresetSample: boolean }>(
    '/ask',
    { question, plantFunction, chatId: existingChatId },
  );
  if (!result) throw new Error('This conversation no longer exists. Start a new chat.');
  return result;
}

export async function getRunSummary(runId = 'latest'): Promise<RunSummary | null> {
  if ((await checkSimulation()) === 'empty') return null;
  return request<RunSummary>(`/runs/${encodeURIComponent(runId)}`);
}

/**
 * Replays a finished run's AgentEvent objects one by one to animate the React Flow graph.
 */
export function streamRunEvents(
  runId: string,
  onEvent: (event: AgentEvent, index: number, total: number) => void,
  onComplete: () => void,
  stepDelayMs = 420,
): () => void {
  let cancelled = false;
  const timers: number[] = [];

  request<RunSummary>(`/runs/${encodeURIComponent(runId)}`)
    .then((run) => {
      if (cancelled || !run) return;
      run.events.forEach((ev, idx) => {
        const t = window.setTimeout(() => {
          onEvent(ev, idx, run.events.length);
          if (idx === run.events.length - 1) onComplete();
        }, idx * stepDelayMs);
        timers.push(t);
      });
    })
    // The page that loaded this run already shows the error state.
    .catch(() => {});

  return () => {
    cancelled = true;
    timers.forEach((t) => window.clearTimeout(t));
  };
}

type EvaluationData = { metrics: EvaluationMetrics; cases: EvaluationCase[] };

export async function getEvaluationData(): Promise<EvaluationData> {
  const empty: EvaluationData = {
    metrics: {
      routingAccuracy: 0,
      answerCorrectness: 0,
      groundedness: 0,
      avgLatencySec: 0,
      tokensPerQuery: 0,
    },
    cases: [],
  };
  if ((await checkSimulation()) === 'empty') return empty;
  return (await request<EvaluationData>('/evaluation')) ?? empty;
}

export async function getRunLogs(): Promise<RunSummary[]> {
  if ((await checkSimulation()) === 'empty') return [];
  return (await request<RunSummary[]>('/runs')) ?? [];
}

export async function getDataSources(): Promise<DataSourceItem[]> {
  if ((await checkSimulation()) === 'empty') return [];
  return (await request<DataSourceItem[]>('/sources')) ?? [];
}
