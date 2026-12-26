import * as React from "react";
import { cn } from "../../lib/utils";

export interface Column<T> {
  key: keyof T;
  header: string;
  align?: "left" | "center" | "right";
  render?: (row: T) => React.ReactNode;
}

export function Table<T extends Record<string, unknown>>({
  columns,
  data,
  className,
}: {
  columns: Column<T>[];
  data: T[];
  className?: string;
}) {
  return (
    <div className={cn("overflow-x-auto rounded-lg border border-border", className)}>
      <table className="min-w-full divide-y divide-border">
        <thead className="bg-surface/70">
          <tr>
            {columns.map((col) => (
              <th
                key={String(col.key)}
                className={cn(
                  "px-3 py-2 text-xs font-medium uppercase tracking-wider text-muted",
                  col.align === "center" && "text-center",
                  col.align === "right" && "text-right",
                  !col.align && "text-left"
                )}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-border bg-panel/40">
          {data.map((row, i) => (
            <tr key={i} className="hover:bg-surface/40">
              {columns.map((col) => (
                <td
                  key={String(col.key)}
                  className={cn(
                    "px-3 py-2 text-sm text-text",
                    col.align === "center" && "text-center",
                    col.align === "right" && "text-right"
                  )}
                >
                  {col.render ? col.render(row) : (row[col.key] as React.ReactNode)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
