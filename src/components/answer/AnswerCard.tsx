import { Check, Database, FileText } from 'lucide-react';
import type { Answer } from '../../types';
import { KpiCard } from '../common/KpiCard';
import { ChartView } from './ChartView';
import { DataTable } from './DataTable';

type AnswerCardProps = {
  answer: Answer;
};

export function AnswerCard({ answer }: AnswerCardProps) {
  return (
    <article className="shadow-soft-card rounded-[22px] border border-[#1c1a22]/5 bg-white px-5 py-5 sm:px-7 sm:py-6">
      {/* Summary */}
      <p className="text-[14.5px] leading-relaxed text-[#1c1a22]">
        {answer.highlightSummaryParts
          ? answer.highlightSummaryParts.map((part, idx) =>
              part.bold ? (
                <strong key={idx} className="font-bold text-[#1c1a22]">
                  {part.text}
                </strong>
              ) : (
                <span key={idx}>{part.text}</span>
              ),
            )
          : answer.summary}
      </p>

      {/* KPI cards */}
      {answer.kpis && answer.kpis.length > 0 && (
        <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {answer.kpis.map((kpi) => (
            <KpiCard key={kpi.label} {...kpi} />
          ))}
        </div>
      )}

      {/* Chart */}
      {answer.chart && (
        <div className="mt-6">
          <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-[12.5px] font-bold text-[#1c1a22]">{answer.chart.title}</h3>
            {answer.chart.legend && (
              <div className="flex items-center gap-3 text-[11.5px]">
                {answer.chart.legend.map((item) => (
                  <span
                    key={item.label}
                    className={
                      item.color === 'data'
                        ? 'font-medium text-[#3f4fb0]'
                        : item.color === 'alert'
                          ? 'font-medium text-[#a04a1c]'
                          : 'font-medium text-[#5f5955]'
                    }
                  >
                    {item.label}
                  </span>
                ))}
              </div>
            )}
          </div>
          <ChartView chart={answer.chart} />
        </div>
      )}

      {/* Data table */}
      {answer.table && (
        <div className={answer.chart ? 'mt-4' : 'mt-5'}>
          <DataTable table={answer.table} />
        </div>
      )}

      {/* Sources and verification badge */}
      <div className="mt-5 flex flex-wrap items-center gap-2">
        {answer.sources.map((src) => {
          const isDoc = src.includes('SOP') || src.includes('.pdf') || src.includes('EHS');
          return (
            <span
              key={src}
              className="inline-flex items-center gap-1.5 rounded-full bg-[#f4f1ee] px-3 py-1 text-[11.5px] font-medium text-[#5f5955]"
            >
              {isDoc ? (
                <FileText className="h-3 w-3 text-[#a04a1c]" />
              ) : (
                <Database className="h-3 w-3 text-[#3f4fb0]" />
              )}
              <span>{src}</span>
            </span>
          );
        })}
        {answer.verified && (
          <span className="inline-flex items-center gap-1 rounded-full bg-[#e9edfb] px-3 py-1 text-[11.5px] font-semibold text-[#3f4fb0]">
            <span>Verified</span>
            <Check className="h-3 w-3 stroke-[2.5]" />
          </span>
        )}
      </div>
    </article>
  );
}

