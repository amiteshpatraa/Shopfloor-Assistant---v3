# Shopfloor Assistant (POC)

## 1. About
A chat assistant for intelligent manufacturing. A user asks about production, quality, inventory, shipments or SOPs. A multi-agent system finds the data or document, checks it and returns a structured answer. A separate view shows how the agents worked.

## 2. Expectations
- Simple, premium chat interface that a shopfloor user can use without training.
- Answers include text, KPI cards, charts and tables only when the question needs them.
- Every answer shows its source and verification status.
- The audience can watch the agents work: node graph, status, reason, query, time, tokens and logs.
- Built at zero cost, using free API tiers and dummy data only.
- Code stays simple, readable and easy to review.

## 3. Current phase: backend connected
The frontend now uses the FastAPI backend in `backend/`. Setup steps are in [../backend/README.md](../backend/README.md). No login yet. This is the original brief: frontend paths below are now under `frontend/`, and `src/mocks/` has been removed.

SQL and SOP search use SQLite only (no Chroma), and Gemini is called directly (no LiteLLM).

## 4. Tech stack
| Part | Choice |
|---|---|
| App | React + Vite + TypeScript |
| Styling | Tailwind CSS |
| Routing | React Router |
| Node graph | React Flow (`@xyflow/react`) |
| Charts | ECharts |
| Icons | Lucide |

## 5. Design system
Match the reference screenshots in `/design`.

- **Font:** Space Grotesk
- **Text:** `#1c1a22`; muted `#5f5955`
- **Surfaces:** page `#e9e7e5`; panel `#fbf9f8`; card `#ffffff`
- **Accents:** orange `#a04a1c` (alerts, gaps); blue `#3f4fb0` (data); navy `#1c1a35` (primary buttons)
- **Glow:** soft peach and blue radial gradients in the background
- **Input box:** gradient border (`#9dabee` → `#f1c3a8` → `#8fa3f2`) with a coloured soft shadow
- **Corners:** window 24px, cards 16–22px, buttons 12–14px
- **Shadows:** large, soft, low opacity; never hard black

## 6. Screens
| Route | Content |
|---|---|
| `/` Home | Sidebar, function tabs (All plant, Production, Quality, Inventory, Shipment), greeting by time of day, input box, 4 quick-start cards, recent chats |
| `/chat/:id` Answer | User message, answer card (summary, KPIs, chart, table, sources, verified badge), follow-up input, agent mesh side panel that opens and closes |
| `/mesh/:runId` Agent mesh | Full-page graph; click a node to see input, reason, tool call, output, time and tokens |
| `/evaluation` | Routing accuracy, answer correctness, groundedness, latency, tokens per query, test case table with pass or fail |
| `/logs` | Table of runs with time, query, agents used, status; filter and search; row opens the run |
| `/sources` | Dummy data sources and SOP files with type and status |

## 7. Agents shown in the graph
Supervisor → Data Analyst and/or Knowledge (SOP) → Verifier → Writer

Node states: `waiting`, `running`, `done`, `skipped`, `failed`. Animate the active edge. A failed check loops back once.

## 8. Mock data and backend contract
Keep all mock data in `src/mocks/`. Access it only through `src/services/api.ts`, so the real backend replaces one file.

The mock should stream events one by one:

```ts
type AgentEvent = {
  runId: string;
  agent: "supervisor" | "data" | "knowledge" | "verifier" | "writer";
  status: "waiting" | "running" | "done" | "skipped" | "failed";
  reason?: string;      // short explanation of the decision
  toolCall?: string;    // e.g. the SQL query
  durationMs?: number;
  tokens?: number;
};

type Answer = {
  summary: string;
  kpis?: { label: string; value: string; tone?: "alert" | "data" }[];
  chart?: { type: "bar" | "line" | "pareto"; title: string; labels: string[];
            series: { name: string; values: number[] }[] };
  table?: { columns: string[]; rows: (string | number)[][] };
  sources: string[];
  verified: boolean;
};
```

Include 4 sample questions: production vs plan, rejection Pareto, parts below safety stock, die changeover SOP (text only, no chart).

## 9. Quality requirements
- Works on laptop and projector; usable on tablet.
- Loading, empty and error states on every screen.
- Keyboard accessible with readable contrast.
- "Demo data" label visible.
- No API keys or real company data in the code.

## 10. Done when
- All screens match the design and navigation works.
- Each sample question gives its own answer and agent run.
- The graph animates step by step.
- `npm install` then `npm run dev` runs without errors.

## 11. Later phase: backend
FastAPI, LangGraph, LiteLLM (free tiers such as NVIDIA NIM, Groq and Gemini), SQLite, Chroma.