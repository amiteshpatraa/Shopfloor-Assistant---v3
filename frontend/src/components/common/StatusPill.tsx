/** Returns "Shift A", "Shift B", or "Shift C" based on current local time.
 *  Shift A: 06:00–14:00  |  Shift B: 14:00–22:00  |  Shift C (Night): 22:00–06:00
 */
function getCurrentShift(): string {
  const h = new Date().getHours();
  if (h >= 6 && h < 14) return 'Shift A';
  if (h >= 14 && h < 22) return 'Shift B';
  return 'Shift C';
}

export function StatusPill() {
  return (
    <span className="inline-flex items-center rounded-full border border-[#1c1a22]/6 bg-white/90 px-3.5 py-1 text-[12px] font-semibold text-[#1c1a22] shadow-[0_4px_14px_-4px_rgba(28,26,34,0.08)]">
      {getCurrentShift()}
    </span>
  );
}
