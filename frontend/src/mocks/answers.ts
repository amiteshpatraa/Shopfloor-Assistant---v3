import type { Answer, QuickStartCard } from '../types';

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
    subtitle: 'Defect Pareto for the last 7 days',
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
    chatId: 'chat-die-changeover',
    category: 'SOP',
    categoryTone: 'alert',
    title: 'Die changeover steps',
    subtitle: 'Procedure with safety checks and source',
    question: 'What are the die changeover steps and safety checks?',
    plantFunction: 'Production',
  },
];

export const SAMPLE_ANSWERS: Record<string, Answer> = {
  'run-prod-today': {
    summary:
      'Output is 1,068 of 1,200 units (89%). Line 2 accounts for 82 of the 132-unit gap.',
    highlightSummaryParts: [
      { text: 'Output is ' },
      { text: '1,068 of 1,200 units (89%). Line 2', bold: true },
      { text: ' accounts for 82 of the 132-unit gap.' },
    ],
    kpis: [
      { label: 'Plan', value: '1,200' },
      { label: 'Actual', value: '1,068' },
      { label: 'Gap', value: '-132', tone: 'alert' },
      { label: 'Attainment', value: '89%', tone: 'data' },
    ],
    chart: {
      type: 'bar',
      title: 'Units by line',
      legend: [
        { label: 'Grey: plan', color: 'muted' },
        { label: 'Blue: actual', color: 'data' },
      ],
      labels: ['Line 1 · 398/420', 'Line 2 · 318/400', 'Line 3 · 352/380'],
      highlightIndex: 1,
      series: [
        { name: 'Plan', values: [420, 400, 380], kind: 'plan' },
        { name: 'Actual', values: [398, 318, 352], kind: 'actual' },
      ],
    },
    table: {
      columns: ['Line 2 stoppage', 'Minutes', 'Share'],
      rows: [
        ['Die changeover', 38, '50%'],
        ['Material wait', 24, '32%'],
        ['Sensor fault', 14, '18%'],
      ],
    },
    sources: ['Source: production_log', 'Source: downtime_log'],
    verified: true,
  },

  'run-quality-pareto': {
    summary:
      'Rejection rose from 1.9% to 3.4% over the last 7 days. Surface burr and dimensional drift drive 72% of all defects.',
    highlightSummaryParts: [
      { text: 'Rejection rose from 1.9% to ' },
      { text: '3.4% over the last 7 days. Surface burr and dimensional drift', bold: true },
      { text: ' drive 72% of all defects.' },
    ],
    kpis: [
      { label: 'Total inspected', value: '8,420' },
      { label: 'Rejected units', value: '286', tone: 'alert' },
      { label: 'Rejection rate', value: '3.4%', tone: 'alert' },
      { label: 'Target limit', value: '2.0%', tone: 'data' },
    ],
    chart: {
      type: 'pareto',
      title: 'Defect Pareto (last 7 days)',
      legend: [
        { label: 'Blue: defect count', color: 'data' },
        { label: 'Orange: cumulative %', color: 'alert' },
      ],
      labels: ['Surface burr', 'Dim. drift', 'Pinholes', 'Crack', 'Other'],
      highlightIndex: 0,
      series: [
        { name: 'Defects', values: [128, 78, 41, 24, 15], kind: 'actual' },
        { name: 'Cumulative %', values: [45, 72, 86, 95, 100], kind: 'pareto_line' },
      ],
    },
    table: {
      columns: ['Defect type', 'Qty', 'Cumulative'],
      rows: [
        ['Surface burr (Line 2 Press B)', 128, '45%'],
        ['Dimensional drift (Line 1 CNC)', 78, '72%'],
        ['Pinholes (Casting Lot C-18)', 41, '86%'],
        ['Edge crack', 24, '95%'],
      ],
    },
    sources: ['Source: quality_inspections', 'Source: SOP-QA-04'],
    verified: true,
  },

  'run-inventory-stock': {
    summary:
      '4 critical parts are below safety stock. Housing Bracket HB-204 faces run-out within 1.4 shifts unless replenished.',
    highlightSummaryParts: [
      { text: '4 critical parts are below safety stock. ' },
      { text: 'Housing Bracket HB-204', bold: true },
      { text: ' faces run-out within 1.4 shifts unless replenished.' },
    ],
    kpis: [
      { label: 'SKUs tracked', value: '142' },
      { label: 'Below safety', value: '4', tone: 'alert' },
      { label: 'Critical (<1 shift)', value: '2', tone: 'alert' },
      { label: 'POs in transit', value: '3', tone: 'data' },
    ],
    chart: {
      type: 'bar',
      title: 'On-hand vs safety stock (units)',
      legend: [
        { label: 'Grey: safety stock', color: 'muted' },
        { label: 'Blue: on-hand', color: 'data' },
      ],
      labels: ['HB-204', 'Seal S-19', 'Bearing B-88', 'Pin P-41'],
      highlightIndex: 0,
      series: [
        { name: 'Safety stock', values: [500, 350, 240, 600], kind: 'plan' },
        { name: 'On-hand', values: [180, 145, 160, 420], kind: 'actual' },
      ],
    },
    table: {
      columns: ['Part code', 'On-hand / Safety', 'Shift cover'],
      rows: [
        ['HB-204 Housing Bracket', '180 / 500', '1.4 shifts'],
        ['S-19 Viton Seal', '145 / 350', '1.8 shifts'],
        ['B-88 Spindle Bearing', '160 / 240', '2.5 shifts'],
        ['P-41 Dowel Pin', '420 / 600', '3.1 shifts'],
      ],
    },
    sources: ['Source: inventory_balance', 'Source: shift_bom_demand'],
    verified: true,
  },

  'run-sop-changeover': {
    summary:
      'Standard die changeover takes 22 minutes across 5 steps. Lockout-Tagout (LOTO) and dual-hand clamp verification are mandatory before dry cycling.',
    highlightSummaryParts: [
      { text: 'Standard die changeover takes ' },
      { text: '22 minutes across 5 steps. Lockout-Tagout (LOTO)', bold: true },
      { text: ' and dual-hand clamp verification are mandatory before dry cycling.' },
    ],
    table: {
      columns: ['Step', 'Action & safety check', 'Target time'],
      rows: [
        ['1. Isolate', 'Engage press main isolator, apply personal LOTO padlock, verify zero energy.', '3 min'],
        ['2. Unclamp', 'Clean bolster rails, release hydraulic die clamps, inspect T-slot bolts.', '5 min'],
        ['3. Swap die', 'Use rated 2T hoist with safety latch; align guide pins onto zero-point stops.', '6 min'],
        ['4. Torque & test', 'Torque clamps to 140 Nm; confirm light-curtain & E-stop interlocks.', '5 min'],
        ['5. First-off', 'Run 2 slow-inch dry cycles, stamp first article, sign off QA gauge check.', '3 min'],
      ],
    },
    sources: ['Source: SOP-PR-12_Die_Changeover.pdf (Rev 4.2)', 'Source: EHS-LOTO-01'],
    verified: true,
  },

  'run-line2-downtime': {
    summary:
      'Line 2 logged 312 downtime minutes this week. Unplanned die changeovers and coil feeder material waits make up 76% of the loss.',
    highlightSummaryParts: [
      { text: 'Line 2 logged ' },
      { text: '312 downtime minutes this week.', bold: true },
      { text: ' Unplanned die changeovers and coil feeder material waits make up 76% of the loss.' },
    ],
    kpis: [
      { label: 'Total downtime', value: '312 m', tone: 'alert' },
      { label: 'Events', value: '14' },
      { label: 'MTTR', value: '22.3 m', tone: 'data' },
      { label: 'Line OEE', value: '74%', tone: 'data' },
    ],
    chart: {
      type: 'line',
      title: 'Line 2 downtime trend (minutes/day)',
      legend: [{ label: 'Blue: daily stoppage minutes', color: 'data' }],
      labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'],
      series: [{ name: 'Downtime (min)', values: [42, 38, 65, 48, 43, 76], kind: 'line' }],
    },
    table: {
      columns: ['Root cause', 'Total minutes', 'Occurrences'],
      rows: [
        ['Die changeover overrun', 148, 5],
        ['Material wait (coil staging)', 89, 4],
        ['Optical sensor fault', 46, 3],
        ['Pneumatic pressure drop', 29, 2],
      ],
    },
    sources: ['Source: downtime_log', 'Source: maintenance_tickets'],
    verified: true,
  },

  'run-followup-line2': {
    summary:
      'Line 2 had 2 unplanned die changeovers today due to rush SKU switching, adding 38 minutes against the 22-minute SOP target.',
    highlightSummaryParts: [
      { text: 'Line 2 had ' },
      { text: '2 unplanned die changeovers today', bold: true },
      { text: ' due to rush SKU switching, adding 38 minutes against the 22-minute SOP target.' },
    ],
    kpis: [
      { label: 'SOP target', value: '22 min', tone: 'data' },
      { label: 'Actual today', value: '38 min', tone: 'alert' },
    ],
    sources: ['Source: downtime_log', 'Source: SOP-PR-12_Die_Changeover.pdf'],
    verified: true,
  },

  'run-shipment-status': {
    summary:
      '14 of 16 scheduled dispatches are loaded or in transit. Two evening orders for Apex Motors await final QA clearance on Line 2.',
    highlightSummaryParts: [
      { text: '14 of 16 scheduled dispatches', bold: true },
      { text: ' are loaded or in transit. Two evening orders for Apex Motors await final QA clearance on Line 2.' },
    ],
    kpis: [
      { label: 'Scheduled', value: '16' },
      { label: 'Dispatched', value: '14', tone: 'data' },
      { label: 'On hold', value: '2', tone: 'alert' },
      { label: 'OTIF rate', value: '94%', tone: 'data' },
    ],
    table: {
      columns: ['Order ID', 'Customer', 'Status'],
      rows: [
        ['SHP-9041', 'Apex Motors', 'Awaiting Line 2 QA'],
        ['SHP-9042', 'Apex Motors', 'Packing in Bay 3'],
        ['SHP-9038', 'Kestrel Auto', 'In transit'],
      ],
    },
    sources: ['Source: dispatch_schedule', 'Source: qa_release_log'],
    verified: true,
  },
};

