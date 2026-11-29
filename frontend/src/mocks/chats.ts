import type { ChatSession } from '../types';
import { SAMPLE_ANSWERS } from './answers';

export const INITIAL_CHATS: ChatSession[] = [
  {
    id: 'chat-production-plan',
    title: 'Plan vs actual today',
    subtitle: 'Line-wise output with gap',
    plantFunction: 'Production',
    isRecent: false,
    turns: [
      {
        id: 'turn-prod-1',
        question: "How is today's production against plan?",
        runId: 'run-prod-today',
        answer: SAMPLE_ANSWERS['run-prod-today'],
        timestamp: '13:04',
      },
    ],
  },
  {
    id: 'chat-rejection-pareto',
    title: 'Rejection trend',
    subtitle: 'Quality, last 30 days',
    plantFunction: 'Quality',
    isRecent: true,
    turns: [
      {
        id: 'turn-qual-1',
        question: 'Why did rejection rise over the last 7 days?',
        runId: 'run-quality-pareto',
        answer: SAMPLE_ANSWERS['run-quality-pareto'],
        timestamp: '11:42',
      },
    ],
  },
  {
    id: 'chat-safety-stock',
    title: 'Parts below safety stock',
    subtitle: 'Shortage risk, next 2 shifts',
    plantFunction: 'Inventory',
    isRecent: false,
    turns: [
      {
        id: 'turn-inv-1',
        question: 'Which parts are below safety stock for the next two shifts?',
        runId: 'run-inventory-stock',
        answer: SAMPLE_ANSWERS['run-inventory-stock'],
        timestamp: '10:15',
      },
    ],
  },
  {
    id: 'chat-die-changeover',
    title: 'Changeover SOP',
    subtitle: 'Steps and safety checks',
    plantFunction: 'Production',
    isRecent: true,
    turns: [
      {
        id: 'turn-sop-1',
        question: 'What are the die changeover steps and safety checks?',
        runId: 'run-sop-changeover',
        answer: SAMPLE_ANSWERS['run-sop-changeover'],
        timestamp: 'Yesterday',
      },
    ],
  },
  {
    id: 'chat-line2-downtime',
    title: 'Line 2 downtime',
    subtitle: 'Top causes this week',
    plantFunction: 'Production',
    isRecent: true,
    turns: [
      {
        id: 'turn-dt-1',
        question: 'What are the top causes of Line 2 downtime this week?',
        runId: 'run-line2-downtime',
        answer: SAMPLE_ANSWERS['run-line2-downtime'],
        timestamp: '12:20',
      },
    ],
  },
];

// Order of the 3 recent chats shown in the sidebar matching design/home.png
export const SIDEBAR_RECENT_IDS = [
  'chat-line2-downtime',
  'chat-rejection-pareto',
  'chat-die-changeover',
];

