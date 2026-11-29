import { ChevronRight } from 'lucide-react';
import type { ReasoningStep } from '../../types';
import { AGENTS } from '../mesh/agents';

/** What each agent decided, in order. These are the agents' stated reasons, not hidden model thoughts. */
export function ReasoningTrace({ steps }: { steps: ReasoningStep[] }) {
  return (
    <details className="group mt-4">
      <summary className="focus-ring flex cursor-pointer list-none items-center gap-1 rounded-[8px] text-[12px] font-semibold text-[#5f5955] hover:text-[#1c1a22] [&::-webkit-details-marker]:hidden">
        <ChevronRight className="h-3.5 w-3.5 transition group-open:rotate-90" />
        <span>
          How this was worked out ({steps.length} {steps.length === 1 ? 'step' : 'steps'})
        </span>
      </summary>
      <ol className="mt-2 space-y-2 border-l-2 border-[#ece8e4] pl-3.5">
        {steps.map((step, idx) => {
          const { label, icon: Icon } = AGENTS[step.agent];
          const failed = step.status === 'failed';
          return (
            <li key={`${step.agent}-${idx}`} className="text-[12px] leading-relaxed">
              <span
                className={`inline-flex items-center gap-1.5 font-semibold ${
                  failed ? 'text-[#a04a1c]' : 'text-[#1c1a22]'
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {label}
                {failed ? ' (check failed)' : ''}
              </span>
              <p className="text-[#5f5955]">{step.text}</p>
            </li>
          );
        })}
      </ol>
    </details>
  );
}
