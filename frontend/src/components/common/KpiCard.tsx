import type { KpiItem } from '../../types';

export function KpiCard({ label, value, tone }: KpiItem) {
  const toneStyles =
    tone === 'alert'
      ? 'bg-[#faeee7] text-[#a04a1c]'
      : tone === 'data'
        ? 'bg-[#eef0fb] text-[#3f4fb0]'
        : 'bg-[#f6f3f0] text-[#1c1a22]';

  const labelColor =
    tone === 'alert'
      ? 'text-[#a04a1c]/85'
      : tone === 'data'
        ? 'text-[#3f4fb0]/85'
        : 'text-[#5f5955]';

  return (
    <div className={`rounded-[14px] px-4 py-3 ${toneStyles}`}>
      <div className={`text-[12px] font-medium ${labelColor}`}>{label}</div>
      <div className="mt-1 text-[22px] leading-tight font-bold tracking-tight">{value}</div>
    </div>
  );
}

