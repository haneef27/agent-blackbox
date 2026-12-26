import * as React from "react";
import { cn } from "../../lib/utils";

export type AlertVariant = "default" | "success" | "warning" | "error";

export function Alert({
  variant = "default",
  title,
  children,
  className,
}: {
  variant?: AlertVariant;
  title?: string;
  children: React.ReactNode;
  className?: string;
}) {
  const styles: Record<AlertVariant, string> = {
    default: "border-border bg-surface/70 text-text",
    success: "border-green/30 bg-green/10 text-green",
    warning: "border-amber/30 bg-amber/10 text-amber",
    error: "border-red/30 bg-red/10 text-red",
  };
  return (
    <div className={cn("rounded-lg border p-3 text-sm", styles[variant], className)}>
      {title && <div className="mb-1 font-semibold">{title}</div>}
      <div className={variant === "default" ? "text-muted" : undefined}>{children}</div>
    </div>
  );
}
