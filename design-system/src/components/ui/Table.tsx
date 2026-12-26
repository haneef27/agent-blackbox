/* ==========================================================================
   Agent Blackbox — Table Component
   Data-driven table with column definitions and hover states.
   Usage:
     <Table
       columns={[{key: "step", header: "Step"}, {key: "verdict", header: "Verdict"}]}
       data={[{step: 1, verdict: "block"}]}
     />
   ========================================================================== */

import * as React from "react"

/** A single column definition for the Table */
export interface Column<T> {
  key: keyof T
  header: string
  align?: "left" | "center" | "right"
  cell?: (row: T) => React.ReactNode
}

/** Table player props */
export interface TableProps<T> {
  columns: Column<T>[]
  data: T[]
  onSort?: (columnKey: keyof T) => void
  className?: string
}

/** Table component */
export function Table<T>({columns, data, onSort, className}: TableProps<T>) {
  return (
    <div className="overflow-x-auto rounded-md border-table {className}">
      <table className="min-w-full divide-y divide-border">
        <thead>
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                className={cn(
                  "p-3 text-left text-xs font-medium text-muted uppercase tracking-wider",
                  "hover:bg-panel/50",
                  onSort && col.key === onSort()
                    ? "bg-panel/50 cursor-pointer"
                    : "",
                  col.align && `text-${col.align}`
                )}
                onClick={() => onSort?.(col.key)}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((row, index) => (
            <tr
              key={index}
              className={cn(
                "hover:bg-panel/50",
                index % 2 === 0 && "bg-panel"
              )}
            >
              {columns.map((col) => (
                <td
                  key={col.key}
                  className={cn(
                    "p-3 text-sm font-normal align-baseline",
                    col.align && `text-${col.align}`
                  )}
                >
                  {col.cell ? col.cell(row) : row[col.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}