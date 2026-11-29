import { useEffect, useRef, useState } from 'react';
import { getSimulationMode, setSimulationMode } from '../../services/api';
import type { ApiSimulationMode } from '../../types';

/** Returns "Shift A", "Shift B", or "Shift C" based on current local time.
 *  Shift A: 06:00–14:00  |  Shift B: 14:00–22:00  |  Shift C (Night): 22:00–06:00
 */
function getCurrentShift(): string {
  const h = new Date().getHours();
  if (h >= 6 && h < 14) return 'Shift A';
  if (h >= 14 && h < 22) return 'Shift B';
  return 'Shift C';
}

type StatusPillProps = {
  variant?: 'shift' | 'compact';
  onModeChange?: (mode: ApiSimulationMode) => void;
};

const MODES: { id: ApiSimulationMode; label: string }[] = [
  { id: 'normal', label: 'Normal data' },
  { id: 'loading', label: 'Loading state' },
  { id: 'empty', label: 'Empty state' },
  { id: 'error', label: 'Error state' },
];

export function StatusPill({ variant = 'shift', onModeChange }: StatusPillProps) {
  const [open, setOpen] = useState(false);
  const [mode, setMode] = useState<ApiSimulationMode>(getSimulationMode());
  const wrapperRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!open) return;
    const onDocClick = (e: MouseEvent) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', onDocClick);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('mousedown', onDocClick);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [open]);

  const handleSelect = (next: ApiSimulationMode) => {
    setSimulationMode(next);
    setMode(next);
    setOpen(false);
    onModeChange?.(next);
  };

  return (
    <div ref={wrapperRef} className="relative inline-block">
      <button
        type="button"
        aria-expanded={open}
        aria-haspopup="menu"
        onClick={() => setOpen((v) => !v)}
        title="Demo data (click to preview loading, empty, or error states)"
        className={
          variant === 'shift'
            ? 'focus-ring inline-flex items-center gap-1.5 rounded-full border border-[#1c1a22]/6 bg-white/90 px-3.5 py-1 text-[12px] font-medium shadow-[0_4px_14px_-4px_rgba(28,26,34,0.08)] transition hover:bg-white'
            : 'focus-ring inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[12px] font-medium text-[#a04a1c] transition hover:bg-[#a04a1c]/8'
        }
      >
        {variant === 'shift' ? (
          <>
            <span className="font-semibold text-[#1c1a22]">{getCurrentShift()}</span>
            <span className="text-[#5f5955]">·</span>
            <span className="font-medium text-[#a04a1c]">
              {mode === 'normal' ? 'Demo data' : `Demo (${mode})`}
            </span>
          </>
        ) : (
          <span>{mode === 'normal' ? 'Demo data' : `Demo (${mode})`}</span>
        )}
      </button>

      {open && (
        <div
          role="menu"
          aria-label="Preview UI states"
          className="shadow-soft-card absolute right-0 z-40 mt-2 w-40 rounded-[14px] border border-[#1c1a22]/8 bg-white p-1.5 text-left"
        >
          <div className="px-2.5 py-1 text-[10px] font-semibold tracking-wider text-[#5f5955] uppercase">
            Preview state
          </div>
          {MODES.map((m) => (
            <button
              key={m.id}
              type="button"
              role="menuitem"
              onClick={() => handleSelect(m.id)}
              className={`focus-ring flex w-full items-center justify-between rounded-[10px] px-2.5 py-1.5 text-[12px] transition ${
                mode === m.id
                  ? 'bg-[#eef0fb] font-semibold text-[#3f4fb0]'
                  : 'text-[#1c1a22] hover:bg-[#fbf9f8]'
              }`}
            >
              <span>{m.label}</span>
              {mode === m.id && <span className="h-1.5 w-1.5 rounded-full bg-[#3f4fb0]" />}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
