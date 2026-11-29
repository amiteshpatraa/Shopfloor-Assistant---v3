import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from 'react';
import { ArrowUp, Sparkles } from 'lucide-react';

type PromptBoxProps = {
  variant?: 'home' | 'followup';
  placeholder?: string;
  disabled?: boolean;
  resetTrigger?: number;
  onSubmit: (value: string) => void;
};

export function PromptBox({
  variant = 'home',
  placeholder = 'Ask anything about your shopfloor',
  disabled = false,
  resetTrigger,
  onSubmit,
}: PromptBoxProps) {
  const [value, setValue] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    if (resetTrigger === undefined) return;
    setValue('');
    textareaRef.current?.focus();
  }, [resetTrigger]);

  const handleSubmit = (e?: FormEvent) => {
    e?.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSubmit(trimmed);
    setValue('');
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement | HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  if (variant === 'followup') {
    return (
      <form
        onSubmit={handleSubmit}
        className="prompt-gradient-box flex items-center gap-3 rounded-[16px] px-4 py-2.5 transition-shadow"
      >
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder={placeholder}
          aria-label={placeholder}
          className="w-full bg-transparent text-[14px] text-[#1c1a22] placeholder-[#5f5955]/75 focus:outline-none disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={disabled || !value.trim()}
          aria-label="Send follow-up question"
          className="focus-ring flex h-9 w-9 shrink-0 items-center justify-center rounded-[11px] bg-[#1c1a35] text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-45"
        >
          <ArrowUp className="h-4 w-4" />
        </button>
      </form>
    );
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="prompt-gradient-box w-full rounded-[20px] px-5 pt-4 pb-3.5 transition-shadow"
    >
      <textarea
        ref={textareaRef}
        rows={2}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={disabled}
        placeholder={placeholder}
        aria-label={placeholder}
        className="w-full resize-none bg-transparent text-[15px] leading-relaxed text-[#1c1a22] placeholder-[#5f5955]/75 focus:outline-none disabled:opacity-60"
      />

      <div className="mt-1 flex items-center justify-end gap-3">
        <span className="inline-flex items-center gap-1.5 text-[12px] font-medium text-[#5f5955]">
          <Sparkles className="h-3.5 w-3.5 text-[#3f4fb0]" />
          <span>Auto routing</span>
        </span>
        <button
          type="submit"
          disabled={disabled || !value.trim()}
          aria-label="Submit question"
          className="focus-ring flex h-9 w-9 items-center justify-center rounded-[12px] bg-[#1c1a35] text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-45"
        >
          <ArrowUp className="h-4 w-4" />
        </button>
      </div>
    </form>
  );
}
