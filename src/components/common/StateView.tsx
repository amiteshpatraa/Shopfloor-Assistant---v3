import { AlertCircle, Inbox, RefreshCw } from 'lucide-react';

type StateViewProps = {
  state: 'loading' | 'empty' | 'error';
  title?: string;
  description?: string;
  onRetry?: () => void;
  actionLabel?: string;
  compact?: boolean;
};

export function StateView({
  state,
  title,
  description,
  onRetry,
  actionLabel = 'Try again',
  compact = false,
}: StateViewProps) {
  if (state === 'loading') {
    return (
      <div
        role="status"
        aria-live="polite"
        aria-label={title ?? 'Loading'}
        className={`rounded-[20px] border border-[#1c1a22]/6 bg-white/95 shadow-soft-card ${
          compact ? 'p-5' : 'p-7'
        }`}
      >
        <div className="animate-pulse space-y-4">
          <div className="h-4 w-2/3 rounded-full bg-[#e9e7e5]" />
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="h-16 rounded-[14px] bg-[#f4f1ee]" />
            <div className="h-16 rounded-[14px] bg-[#f4f1ee]" />
            <div className="h-16 rounded-[14px] bg-[#faeee7]/70" />
            <div className="h-16 rounded-[14px] bg-[#eef0fb]/70" />
          </div>
          {!compact && <div className="h-40 rounded-[16px] bg-[#f6f4f2]" />}
        </div>
        <span className="sr-only">{title ?? 'Loading content'}</span>
      </div>
    );
  }

  const isError = state === 'error';

  return (
    <div
      role={isError ? 'alert' : 'status'}
      className={`flex flex-col items-center justify-center rounded-[20px] border bg-white text-center shadow-soft-card ${
        isError ? 'border-[#a04a1c]/20' : 'border-[#1c1a22]/6'
      } ${compact ? 'px-5 py-8' : 'px-6 py-12'}`}
    >
      <div
        className={`mb-3 flex h-11 w-11 items-center justify-center rounded-[14px] ${
          isError ? 'bg-[#faeee7] text-[#a04a1c]' : 'bg-[#eef0fb] text-[#3f4fb0]'
        }`}
      >
        {isError ? <AlertCircle className="h-5 w-5" /> : <Inbox className="h-5 w-5" />}
      </div>
      <h3 className="text-[15px] font-semibold text-[#1c1a22]">
        {title ?? (isError ? 'Something went wrong' : 'Nothing to show yet')}
      </h3>
      <p className="mt-1 max-w-md text-[13px] text-[#5f5955]">
        {description ??
          (isError
            ? 'We could not load this shopfloor view right now.'
            : 'No records match your current selection.')}
      </p>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="focus-ring mt-4 inline-flex items-center gap-2 rounded-[12px] bg-[#1c1a35] px-4 py-2 text-[13px] font-medium text-white transition hover:opacity-95"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          {actionLabel}
        </button>
      )}
    </div>
  );
}

