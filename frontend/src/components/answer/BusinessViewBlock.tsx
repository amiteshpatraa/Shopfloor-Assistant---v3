import { Briefcase } from 'lucide-react';
import type { BusinessView } from '../../types';

export function BusinessViewBlock({ view }: { view: BusinessView }) {
  return (
    <section aria-label="Business view" className="mt-5 rounded-[16px] bg-[#eef0fb]/60 px-4 py-3.5">
      <h3 className="flex items-center gap-1.5 text-[12.5px] font-bold text-[#3f4fb0]">
        <Briefcase className="h-3.5 w-3.5" />
        <span>Business view</span>
      </h3>
      <ul className="mt-2 list-disc space-y-1 pl-4 text-[12.5px] leading-relaxed text-[#1c1a22]">
        {view.findings.map((finding) => (
          <li key={finding}>{finding}</li>
        ))}
      </ul>
      {view.impact && (
        <p className="mt-2 text-[12.5px] leading-relaxed text-[#1c1a22]">
          <span className="font-semibold">Impact: </span>
          {view.impact}
        </p>
      )}
      {view.actions.length > 0 && (
        <>
          <div className="mt-2 text-[12.5px] font-semibold text-[#1c1a22]">Next actions</div>
          <ol className="mt-1 list-decimal space-y-1 pl-4 text-[12.5px] leading-relaxed text-[#1c1a22]">
            {view.actions.map((action) => (
              <li key={action}>{action}</li>
            ))}
          </ol>
        </>
      )}
    </section>
  );
}
