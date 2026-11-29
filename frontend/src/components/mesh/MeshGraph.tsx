import { useMemo } from 'react';
import {
  Background,
  Controls,
  Handle,
  MarkerType,
  Position,
  ReactFlow,
  type Edge,
  type Node,
  type NodeProps,
} from '@xyflow/react';
import {
  BookOpen,
  Compass,
  Database,
  MessageSquare,
  PenLine,
  ShieldCheck,
} from 'lucide-react';
import type { AgentRole, NodeStatus } from '../../types';

const ROLE_ICON: Record<AgentRole, typeof Compass> = {
  supervisor: Compass,
  data: Database,
  knowledge: BookOpen,
  verifier: ShieldCheck,
  writer: PenLine,
};

export type MeshNodeState = {
  status: NodeStatus;
  subtitle: string;
};

type AgentNodeData = {
  label: string;
  role: AgentRole | 'query';
  status: NodeStatus;
  subtitle?: string;
  selected?: boolean;
  compact?: boolean;
};

function AgentNodeCard({ data }: NodeProps<Node<AgentNodeData>>) {
  if (data.role === 'query') {
    return (
      <div className="flex min-w-[138px] items-center justify-center gap-1.5 rounded-[13px] bg-[#1c1a35] px-5 py-2.5 text-[12.5px] font-semibold text-white shadow-[0_10px_24px_-8px_rgba(28,26,53,0.45)]">
        <MessageSquare className="h-3.5 w-3.5 text-white/85" />
        <span>{data.label}</span>
        <Handle type="source" position={Position.Bottom} className="!opacity-0" />
      </div>
    );
  }

  const RoleIcon = ROLE_ICON[data.role];

  const isSupervisor = data.role === 'supervisor';
  const isSkipped = data.status === 'skipped';
  const isFailed = data.status === 'failed';
  const isRunning = data.status === 'running';
  const isWaiting = data.status === 'waiting';

  let containerClass = 'border-[#8fa3f2] bg-white text-[#1c1a22]';
  let subtitleClass = 'text-[#5f5955]';

  if (isSkipped) {
    containerClass = 'border-dashed border-[#d1cbc6] bg-[#f3f1ef] text-[#5f5955]';
  } else if (isFailed) {
    containerClass = 'border-[#a04a1c] bg-[#faeee7] text-[#a04a1c]';
    subtitleClass = 'text-[#a04a1c]';
  } else if (isWaiting) {
    containerClass = 'border-[#e4e0dc] bg-white/80 text-[#5f5955]';
  } else if (isSupervisor) {
    containerClass = 'border-[#e8a684] bg-[#fffdfc] text-[#1c1a22]';
  } else if (isRunning) {
    containerClass =
      'border-[#3f4fb0] bg-[#f6f8ff] text-[#1c1a22] shadow-[0_0_0_4px_rgba(63,79,176,0.14)]';
    subtitleClass = 'text-[#3f4fb0] font-medium';
  }

  const selectedRing = data.selected
    ? 'shadow-[0_10px_24px_-6px_rgba(63,79,176,0.28)] ring-2 ring-[#3f4fb0]/25'
    : 'shadow-[0_6px_18px_-8px_rgba(28,26,34,0.12)]';

  return (
    <div
      className={`min-w-[132px] cursor-pointer rounded-[14px] border-[1.5px] px-3.5 py-2 text-center transition ${containerClass} ${selectedRing}`}
    >
      <Handle type="target" position={Position.Top} className="!opacity-0" />
      <div className="flex items-center justify-center gap-1.5 text-[12.5px] font-bold">
        {isRunning ? (
          <span className="inline-block h-2 w-2 animate-ping rounded-full bg-[#3f4fb0]" />
        ) : (
          <RoleIcon
            className={`h-3.5 w-3.5 ${
              isSkipped
                ? 'text-[#5f5955]/70'
                : isFailed || isSupervisor
                  ? 'text-[#a04a1c]'
                  : 'text-[#3f4fb0]'
            }`}
          />
        )}
        <span>{data.label}</span>
      </div>
      {data.subtitle && (
        <div className={`mt-0.5 text-[10.5px] ${subtitleClass}`}>{data.subtitle}</div>
      )}
      <Handle type="source" position={Position.Bottom} className="!opacity-0" />
    </div>
  );
}

const nodeTypes = { agentNode: AgentNodeCard };

type MeshGraphProps = {
  nodeStates: Record<AgentRole, MeshNodeState>;
  selectedRole: AgentRole;
  onSelectRole: (role: AgentRole) => void;
  hasRetryLoop: boolean;
  fullPage?: boolean;
};

export function MeshGraph({
  nodeStates,
  selectedRole,
  onSelectRole,
  hasRetryLoop,
  fullPage = false,
}: MeshGraphProps) {
  const nodes: Node<AgentNodeData>[] = useMemo(() => {
    const xCenter = fullPage ? 220 : 128;
    const xLeft = fullPage ? 105 : 42;
    const xRight = fullPage ? 335 : 210;
    const yStep = fullPage ? 94 : 76;

    return [
      {
        id: 'query',
        type: 'agentNode',
        position: { x: xCenter - 68, y: 8 },
        data: { label: 'User query', role: 'query', status: 'done' },
        draggable: false,
      },
      {
        id: 'supervisor',
        type: 'agentNode',
        position: { x: xCenter - 68, y: 8 + yStep },
        data: {
          label: 'Supervisor',
          role: 'supervisor',
          status: nodeStates.supervisor.status,
          subtitle: nodeStates.supervisor.subtitle,
          selected: selectedRole === 'supervisor',
        },
        draggable: false,
      },
      {
        id: 'data',
        type: 'agentNode',
        position: { x: xLeft - 42, y: 8 + yStep * 2 },
        data: {
          label: 'Data analyst',
          role: 'data',
          status: nodeStates.data.status,
          subtitle: nodeStates.data.subtitle,
          selected: selectedRole === 'data',
        },
        draggable: false,
      },
      {
        id: 'knowledge',
        type: 'agentNode',
        position: { x: xRight - 42, y: 8 + yStep * 2 },
        data: {
          label: 'Knowledge',
          role: 'knowledge',
          status: nodeStates.knowledge.status,
          subtitle: nodeStates.knowledge.subtitle,
          selected: selectedRole === 'knowledge',
        },
        draggable: false,
      },
      {
        id: 'verifier',
        type: 'agentNode',
        position: { x: xCenter - 68, y: 8 + yStep * 3 },
        data: {
          label: 'Verifier',
          role: 'verifier',
          status: nodeStates.verifier.status,
          subtitle: nodeStates.verifier.subtitle,
          selected: selectedRole === 'verifier',
        },
        draggable: false,
      },
      {
        id: 'writer',
        type: 'agentNode',
        position: { x: xCenter - 68, y: 8 + yStep * 4 },
        data: {
          label: 'Writer',
          role: 'writer',
          status: nodeStates.writer.status,
          subtitle: nodeStates.writer.subtitle,
          selected: selectedRole === 'writer',
        },
        draggable: false,
      },
    ];
  }, [nodeStates, selectedRole, fullPage]);

  const edges: Edge[] = useMemo(() => {
    const isDataSkipped = nodeStates.data.status === 'skipped';
    const isKnowledgeSkipped = nodeStates.knowledge.status === 'skipped';

    const edgeColor = (status: NodeStatus, fallback = '#7e8ee8') => {
      if (status === 'running') return '#3f4fb0';
      if (status === 'failed') return '#a04a1c';
      if (status === 'skipped' || status === 'waiting') return '#d4cfca';
      return fallback;
    };

    const base: Edge[] = [
      {
        id: 'e-query-sup',
        source: 'query',
        target: 'supervisor',
        type: 'smoothstep',
        animated: nodeStates.supervisor.status === 'running',
        style: { stroke: '#7e8ee8', strokeWidth: 1.75 },
      },
      {
        id: 'e-sup-data',
        source: 'supervisor',
        target: 'data',
        type: 'smoothstep',
        animated: nodeStates.data.status === 'running',
        style: {
          stroke: edgeColor(nodeStates.data.status),
          strokeWidth: 1.75,
          strokeDasharray: isDataSkipped ? '5 4' : undefined,
        },
      },
      {
        id: 'e-sup-knowledge',
        source: 'supervisor',
        target: 'knowledge',
        type: 'smoothstep',
        animated: nodeStates.knowledge.status === 'running',
        style: {
          stroke: edgeColor(nodeStates.knowledge.status),
          strokeWidth: 1.6,
          strokeDasharray: isKnowledgeSkipped ? '5 4' : undefined,
        },
      },
      {
        id: 'e-data-verifier',
        source: 'data',
        target: 'verifier',
        type: 'smoothstep',
        animated:
          nodeStates.verifier.status === 'running' && !isDataSkipped,
        style: {
          stroke: isDataSkipped ? '#dcd7d2' : edgeColor(nodeStates.verifier.status),
          strokeWidth: 1.75,
          strokeDasharray: isDataSkipped ? '5 4' : undefined,
        },
      },
      {
        id: 'e-knowledge-verifier',
        source: 'knowledge',
        target: 'verifier',
        type: 'smoothstep',
        animated:
          nodeStates.verifier.status === 'running' && !isKnowledgeSkipped,
        style: {
          stroke: isKnowledgeSkipped ? '#dcd7d2' : edgeColor(nodeStates.verifier.status),
          strokeWidth: 1.5,
          strokeDasharray: isKnowledgeSkipped ? '5 4' : undefined,
        },
      },
      {
        id: 'e-verifier-writer',
        source: 'verifier',
        target: 'writer',
        type: 'smoothstep',
        animated: nodeStates.writer.status === 'running',
        style: {
          stroke: edgeColor(nodeStates.writer.status),
          strokeWidth: 1.75,
        },
      },
    ];

    if (hasRetryLoop) {
      base.push({
        id: 'e-retry-loop',
        source: 'verifier',
        target: 'data',
        type: 'smoothstep',
        label: fullPage ? 'Retry 1x' : '↺',
        labelStyle: { fill: '#a04a1c', fontSize: 10, fontWeight: 700 },
        labelBgStyle: { fill: '#faeee7', fillOpacity: 0.95 },
        animated: nodeStates.data.status === 'running',
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: '#a04a1c',
          width: 14,
          height: 14,
        },
        style: {
          stroke: '#a04a1c',
          strokeWidth: 1.75,
          strokeDasharray: '4 3',
        },
      });
    }

    return base;
  }, [nodeStates, hasRetryLoop, fullPage]);

  return (
    <div className={fullPage ? 'h-[460px] w-full' : 'h-[372px] w-full'}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: fullPage ? 0.16 : 0.08 }}
        nodesDraggable={false}
        nodesConnectable={false}
        zoomOnScroll={fullPage}
        panOnDrag={fullPage}
        preventScrolling={!fullPage}
        onNodeClick={(_, node) => {
          const role = node.data?.role as AgentRole | 'query' | undefined;
          if (role && role !== 'query') {
            onSelectRole(role);
          }
        }}
      >
        {fullPage && <Background color="#e5e0db" gap={18} size={1} />}
        {fullPage && <Controls showInteractive={false} />}
      </ReactFlow>
    </div>
  );
}

