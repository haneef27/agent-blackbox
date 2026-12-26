import * as React from "react";
import { cn } from "../../lib/utils";

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  hint?: string;
}

export function Input({ label, hint, className, id, ...props }: InputProps) {
  const inputId = id || (label ? label.toLowerCase().replace(/[^a-z0-9]+/g, "-") : undefined);
  return (
    <div className="space-y-1.5">
      {label && (
        <label htmlFor={inputId} className="block text-xs font-medium text-muted">
          {label}
        </label>
      )}
      <input
        id={inputId}
        className={cn(
          "block h-10 w-full rounded-md border border-border bg-bg/80 px-3 py-2 text-sm text-text placeholder:text-muted/70 shadow-sm transition focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/30",
          className
        )}
        {...props}
      />
      {hint && <p className="text-[11px] text-muted">{hint}</p>}
    </div>
  );
}
