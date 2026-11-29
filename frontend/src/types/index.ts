export type AgentRole =
  | 'supervisor'
  | 'assistant'
  | 'data'
  | 'knowledge'
  | 'verifier'
  | 'business'
  | 'writer';

export type NodeStatus = 'waiting' | 'running' | 'done' | 'skipped' | 'failed';

export type AgentEvent = {
  runId: string;
  agent: AgentRole;
  status: NodeStatus;
  reason?: string;
  toolCall?: string;
  inputSummary?: string;
  outputSummary?: string;
  durationMs?: number;
  tokens?: number;
  subtitle?: string;
  model?: string;
  isRetry?: boolean;
};

export type KpiTone = 'alert' | 'data';

export type KpiItem = {
  label: string;
  value: string;
  tone?: KpiTone;
};

export type ChartSpec = {
  type: 'bar' | 'line' | 'pareto';
  title: string;
  legend?: { label: string; color: 'muted' | 'data' | 'alert' }[];
  labels: string[];
  highlightIndex?: number;
  series: {
    name: string;
    values: number[];
    kind?: 'plan' | 'actual' | 'line' | 'pareto_line';
  }[];
};

export type TableSpec = {
  columns: string[];
  rows: (string | number)[][];
};

/** A document section the answer relied on. Built by the backend from the PDF, not by the model. */
export type Reference = {
  id: string;
  file: string;
  title: string;
  section: string;
  page: number;
  excerpt: string;
  url: string;
};

export type BusinessView = {
  findings: string[];
  impact: string;
  actions: string[];
};

export type ReasoningStep = {
  agent: AgentRole;
  status: NodeStatus;
  text: string;
};

export type Answer = {
  summary: string;
  highlightSummaryParts?: { text: string; bold?: boolean }[];
  kpis?: KpiItem[];
  chart?: ChartSpec;
  table?: TableSpec;
  sources: string[];
  verified: boolean;
  kind?: 'quick';
  understoodAs?: string;
  analysis?: BusinessView;
  references?: Reference[];
  reasoning?: ReasoningStep[];
};

export type PlantFunction = 'All plant' | 'Production' | 'Quality' | 'Inventory' | 'Shipment';

export type QuickStartCard = {
  id: string;
  chatId: string;
  category: 'PRODUCTION' | 'QUALITY' | 'INVENTORY' | 'SOP';
  categoryTone: 'alert' | 'data';
  title: string;
  subtitle: string;
  question: string;
  plantFunction: PlantFunction;
};

export type ChatTurn = {
  id: string;
  question: string;
  runId: string;
  answer: Answer;
  timestamp: string;
};

/** What the backend remembers about a conversation. */
export type ChatMemory = {
  focus: Partial<Record<'line' | 'part' | 'customer' | 'period', string>>;
  openQuestion: string;
  findings: string[];
};

export type ChatSession = {
  memory?: ChatMemory;
  id: string;
  title: string;
  subtitle: string;
  plantFunction: PlantFunction;
  turns: ChatTurn[];
  isRecent?: boolean;
};

export type RunSummary = {
  runId: string;
  chatId: string;
  timestamp: string;
  query: string;
  plantFunction: PlantFunction;
  agentsUsed: AgentRole[];
  status: 'passed' | 'retried' | 'failed';
  totalDurationMs: number;
  llmCalls: number;
  tokens: number;
  groundedPct: number;
  events: AgentEvent[];
};

export type EvaluationMetrics = {
  routingAccuracy: number;
  answerCorrectness: number;
  groundedness: number;
  avgLatencySec: number;
  tokensPerQuery: number;
};

export type EvaluationCase = {
  id: string;
  question: string;
  expectedRoute: string;
  actualRoute: string;
  groundedness: number;
  latencySec: number;
  tokens: number;
  status: 'Pass' | 'Fail';
  runId: string;
};

export type DataSourceItem = {
  id: string;
  name: string;
  kind: 'SQL Table' | 'SOP Document';
  domain: PlantFunction;
  recordsOrPages: string;
  lastUpdated: string;
  status: 'Connected' | 'Indexed' | 'Syncing' | 'Error';
  description: string;
};

export type ApiSimulationMode = 'normal' | 'loading' | 'empty' | 'error';

