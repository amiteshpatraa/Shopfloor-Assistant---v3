/** The user's question, shown as soon as it is sent, before the answer exists. */
export function PendingQuestion({ text }: { text: string }) {
  return (
    <div className="flex justify-end">
      <div className="max-w-[85%] rounded-[15px] bg-[#1c1a35] px-4 py-2.5 text-[13.5px] font-medium break-words text-white shadow-[0_8px_22px_-8px_rgba(28,26,53,0.45)]">
        {text}
      </div>
    </div>
  );
}
