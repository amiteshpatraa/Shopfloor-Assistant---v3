import { BookOpen, Briefcase, Compass, Database, MessageSquare, PenLine, ShieldCheck } from 'lucide-react';
import type { AgentEvent, AgentRole, NodeStatus } from '../../types';

export type MeshNodeState = {
  status: NodeStatus;
  subtitle: string;
};

export const AGENTS: Record<AgentRole, { label: string; icon: typeof Compass }> = {
  supervisor: { label: 'Supervisor', icon: Compass },
  assistant: { label: 'Assistant', icon: MessageSquare },
  data: { label: 'Data analyst', icon: Database },
  knowledge: { label: 'Knowledge', icon: BookOpen },
  verifier: { label: 'Verifier', icon: ShieldCheck },
  business: { label: 'Business analyst', icon: Briefcase },
  writer: { label: 'Writer', icon: PenLine },
};

export const AGENT_ROLES = Object.keys(AGENTS) as AgentRole[];

/** Which agents the graph has to draw for a run. */
export type GraphShape = 'quick' | 'standard' | 'analysis';

export function graphShape(events: AgentEvent[]): GraphShape {
  const took = (role: AgentRole) => events.some((e) => e.agent === role && e.status !== 'skipped');
  if (took('assistant')) return 'quick';
  return took('business') ? 'analysis' : 'standard';
}

export function nodeStatesFrom(events: AgentEvent[]): Record<AgentRole, MeshNodeState> {
  const states = Object.fromEntries(
    AGENT_ROLES.map((role) => [role, { status: 'waiting', subtitle: 'Waiting' }]),
  ) as Record<AgentRole, MeshNodeState>;
  for (const ev of events) {
    states[ev.agent] = { status: ev.status, subtitle: ev.subtitle ?? ev.status };
  }
  return states;
}

/** The most informative agent of a finished run, selected once the replay ends. */
export function focusRole(events: AgentEvent[]): AgentRole {
  const order: AgentRole[] = ['data', 'knowledge', 'assistant'];
  return order.find((role) => events.some((e) => e.agent === role && e.status === 'done')) ?? 'supervisor';
}
