import type { TableSpec } from '../../types';

type DataTableProps = {
  table: TableSpec;
};

export function DataTable({ table }: DataTableProps) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-left">
        <thead>
          <tr className="border-b border-[#ece8e4]">
            {table.columns.map((col, idx) => (
              <th
                key={col}
                scope="col"
                className={`py-2.5 text-[12px] font-semibold text-[#5f5955] ${
                  idx === 0
                    ? 'pr-4 text-left'
                    : idx === table.columns.length - 1
                      ? 'pl-4 text-right'
                      : 'px-4 text-center'
                }`}
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {table.rows.map((row, rIdx) => (
            <tr
              key={rIdx}
              className="border-b border-[#f2eeea] last:border-b-0"
            >
              {row.map((cell, cIdx) => (
                <td
                  key={cIdx}
                  className={`py-3 text-[13.5px] text-[#1c1a22] ${
                    cIdx === 0
                      ? 'pr-4 font-medium'
                      : cIdx === row.length - 1
                        ? 'pl-4 text-right tabular-nums'
                        : 'px-4 text-center tabular-nums'
                  }`}
                >
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

