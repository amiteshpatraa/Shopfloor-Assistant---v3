import { ExternalLink, FileText } from 'lucide-react';
import type { Reference } from '../../types';

export function ReferenceList({ references }: { references: Reference[] }) {
  return (
    <section aria-label="Reference sources" className="mt-5">
      <h3 className="text-[12.5px] font-bold text-[#1c1a22]">Reference sources</h3>
      <ul className="mt-2 space-y-2">
        {references.map((ref) => (
          <li key={ref.id} className="rounded-[14px] border border-[#1c1a22]/6 bg-[#fbf9f8] px-3.5 py-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex min-w-0 items-center gap-1.5 text-[12.5px] font-semibold text-[#1c1a22]">
                <FileText className="h-3.5 w-3.5 shrink-0 text-[#a04a1c]" />
                <span>Section {ref.section}</span>
              </div>
              <a
                href={ref.url}
                target="_blank"
                rel="noreferrer"
                aria-label={`Open ${ref.file} at page ${ref.page}`}
                className="focus-ring inline-flex items-center gap-1 rounded-[8px] text-[11.5px] font-semibold text-[#3f4fb0] hover:underline"
              >
                <span>Open page {ref.page}</span>
                <ExternalLink className="h-3 w-3" />
              </a>
            </div>
            <div className="mt-0.5 text-[11.5px] break-words text-[#5f5955]">
              {ref.title} · {ref.file} · page {ref.page}
            </div>
            <p className="mt-1.5 text-[12px] leading-relaxed text-[#5f5955]">{ref.excerpt}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}
