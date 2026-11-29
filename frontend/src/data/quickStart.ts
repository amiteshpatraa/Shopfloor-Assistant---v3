import type { QuickStartCard } from '../types';

export const QUICK_START_CARDS: QuickStartCard[] = [
  {
    id: 'qs-production',
    chatId: 'chat-production-plan',
    category: 'PRODUCTION',
    categoryTone: 'alert',
    title: 'Plan vs actual today',
    subtitle: 'Line-wise output with the gap and reasons',
    question: "How is today's production against plan?",
    plantFunction: 'Production',
  },
  {
    id: 'qs-quality',
    chatId: 'chat-rejection-pareto',
    category: 'QUALITY',
    categoryTone: 'data',
    title: 'Why did rejection rise?',
    subtitle: 'ADAS defect Pareto for the last 7 days',
    question: 'Why did rejection rise over the last 7 days?',
    plantFunction: 'Quality',
  },
  {
    id: 'qs-inventory',
    chatId: 'chat-safety-stock',
    category: 'INVENTORY',
    categoryTone: 'data',
    title: 'Parts below safety stock',
    subtitle: 'Shortage risk for the next two shifts',
    question: 'Which parts are below safety stock for the next two shifts?',
    plantFunction: 'Inventory',
  },
  {
    id: 'qs-sop',
    chatId: 'chat-reflow-changeover',
    category: 'SOP',
    categoryTone: 'alert',
    title: 'PCB reflow changeover steps',
    subtitle: 'Procedure with safety checks and source',
    question: 'What are the PCB reflow oven changeover steps and safety checks?',
    plantFunction: 'Production',
  },
];
