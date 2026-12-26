import * as React from "react";
import { cn } from "../../lib/utils";

export interface CardProps extends Omit<React.HTMLAttributes<HTMLDivElement>, "title"> {
  title?: React.ReactNode;
  description?: React.ReactNode;
  action?: React.ReactNode;
}

export function Card({ title, description, action, className, children, ...props }: CardProps) {
  return (
    <div
      className={cn("rounded-xl border border-border bg-panel/95 p-5 shadow-glow backdrop-blur", className)}
      {...props}
    >
      {(title || description || action) && (
        <div className="mb-4 flex items-start justify-between gap-4">
          <div>
            {title && <h3 className="text-sm font-semibold tracking-wide text-text">{title}</h3>}
            {description && <p className="mt-1 text-xs text-muted">{description}</p>}
          </div>
          {action ? <div className="shrink-0">{action}</div> : null}
        </div>
      )}
      <div className="space-y-3">{children}</div>
    </div>
  );
}
