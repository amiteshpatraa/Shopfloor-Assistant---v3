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
import { MessageSquare } from 'lucide-react';
import type { AgentRole, NodeStatus } from '../../types';
import { AGENTS, type GraphShape, type MeshNodeState } from './agents';

// Fixed node sizes and handle points: React Flow then never has to measure a node, which
// matters because nodes are rebuilt on every agent event.
const NODE_WIDTH = 148;

function sized(node: Node<AgentNodeData>): Node<AgentNodeData> {
  const width = NODE_WIDTH;
  const height = node.id === 'query' ? 40 : 52;
  return {
    ...node,
    width,
    height,
    handles: [
      { type: 'target', position: Position.Top, x: width / 2, y: 0, width: 1, height: 1 },
      { type: 'source', position: Position.Bottom, x: width / 2, y: height, width: 1, height: 1 },
    ],
  };
}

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
      <div className="flex h-full w-full items-center justify-center gap-1.5 rounded-[13px] bg-[#1c1a35] px-5 py-2.5 text-[12.5px] font-semibold text-white shadow-[0_10px_24px_-8px_rgba(28,26,53,0.45)]">
        <MessageSquare className="h-3.5 w-3.5 text-white/85" />
        <span>{data.label}</span>
        <Handle type="source" position={Position.Bottom} className="!opacity-0" />
      </div>
    );
  }

  const RoleIcon = AGENTS[data.role].icon;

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
      className={`flex h-full w-full cursor-pointer flex-col justify-center rounded-[14px] border-[1.5px] px-2 text-center transition ${containerClass} ${selectedRing}`}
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

const ROWS: Record<GraphShape, AgentRole[][]> = {
  quick: [['supervisor'], ['assistant']],
  standard: [['supervisor'], ['data', 'knowledge'], ['verifier'], ['writer']],
  analysis: [['supervisor'], ['data', 'knowledge'], ['verifier'], ['business'], ['writer']],
};

function edgeColor(status: NodeStatus) {
  if (status === 'running') return '#3f4fb0';
  if (status === 'failed') return '#a04a1c';
  if (status === 'waiting') return '#d4cfca';
  return '#7e8ee8';
}

type MeshGraphProps = {
  shape: GraphShape;
  nodeStates: Record<AgentRole, MeshNodeState>;
  selectedRole: AgentRole;
  onSelectRole: (role: AgentRole) => void;
  hasRetryLoop: boolean;
  fullPage?: boolean;
};

export function MeshGraph({
  shape,
  nodeStates,
  selectedRole,
  onSelectRole,
  hasRetryLoop,
  fullPage = false,
}: MeshGraphProps) {
  const nodes: Node<AgentNodeData>[] = useMemo(() => {
    const xCenter = fullPage ? 220 : 128;
    const spread = fullPage ? 115 : 82;
    const x = xCenter - NODE_WIDTH / 2;
    const yStep = fullPage ? 94 : 76;

    const query: Node<AgentNodeData> = {
      id: 'query',
      type: 'agentNode',
      position: { x, y: 8 },
      data: { label: 'User query', role: 'query', status: 'done' },
      draggable: false,
    };
    const agents = ROWS[shape].flatMap((row, level) =>
      row.map(
        (role, column): Node<AgentNodeData> => ({
          id: role,
          type: 'agentNode',
          position: {
            x: row.length > 1 ? x + (column === 0 ? -spread : spread) : x,
            y: 8 + yStep * (level + 1),
          },
          data: {
            label: AGENTS[role].label,
            role,
            status: nodeStates[role].status,
            subtitle: nodeStates[role].subtitle,
            selected: selectedRole === role,
          },
          draggable: false,
        }),
      ),
    );
    return [query, ...agents];
  }, [shape, nodeStates, selectedRole, fullPage]);

  const edges: Edge[] = useMemo(() => {
    const rows = ROWS[shape];
    const base: Edge[] = [
      {
        id: 'e-query-supervisor',
        source: 'query',
        target: 'supervisor',
        type: 'smoothstep',
        animated: nodeStates.supervisor.status === 'running',
        style: { stroke: '#7e8ee8', strokeWidth: 1.75 },
      },
    ];

    // every agent of a row feeds every agent of the next row
    rows.slice(1).forEach((row, i) => {
      for (const source of rows[i]) {
        for (const target of row) {
          const skipped = [source, target].some((role) => nodeStates[role].status === 'skipped');
          base.push({
            id: `e-${source}-${target}`,
            source,
            target,
            type: 'smoothstep',
            animated: !skipped && nodeStates[target].status === 'running',
            style: {
              stroke: skipped ? '#dcd7d2' : edgeColor(nodeStates[target].status),
              strokeWidth: 1.7,
              strokeDasharray: skipped ? '5 4' : undefined,
            },
          });
        }
      }
    });

    if (hasRetryLoop && shape !== 'quick') {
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
  }, [shape, nodeStates, hasRetryLoop, fullPage]);

  return (
    <div className={fullPage ? 'h-[520px] w-full' : 'h-[372px] w-full'}>
      <ReactFlow
        key={shape}
        nodes={nodes.map(sized)}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: fullPage ? 0.16 : 0.08, maxZoom: fullPage ? 1.3 : 1.1 }}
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

