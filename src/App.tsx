import { Navigate, Route, Routes } from 'react-router-dom';
import { AgentMeshPage } from './pages/AgentMeshPage';
import { AnswerPage } from './pages/AnswerPage';
import { EvaluationPage } from './pages/EvaluationPage';
import { HomePage } from './pages/HomePage';
import { LogsPage } from './pages/LogsPage';
import { SourcesPage } from './pages/SourcesPage';

export function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/chat/:id" element={<AnswerPage />} />
      <Route path="/mesh" element={<Navigate to="/mesh/run-prod-today" replace />} />
      <Route path="/mesh/:runId" element={<AgentMeshPage />} />
      <Route path="/evaluation" element={<EvaluationPage />} />
      <Route path="/logs" element={<LogsPage />} />
      <Route path="/sources" element={<SourcesPage />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;

