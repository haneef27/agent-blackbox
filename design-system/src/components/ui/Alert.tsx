/* ==========================================================================
   Agent Blackbox — Alert Component
   Variant-styled feedback messages for errors, warnings, success.
   Usage: <Alert variant="error">Something went wrong</Alert>
   ========================================================================== */

import * as React from "react"

/** Alert variant */
export type AlertVariant = "default" | "destructive" | "success" | "warning"

/** Alert props */
export interface AlertProps {
  variant?: AlertVariant
  children: React.ReactNode
  className?: string
}

/** Alert component */
export function Alert({
  variant = "default",
  children,
  className,
}: AlertProps) {
  const variants = {
    default: "bg-border text-text border border-border",
    destructive: "bg-error/10 text-error border-error/20",
    success: "bg-success/10 text-success border-success/20",
    warning: "bg-warning/10 text-warning border-warning/20",
  }

  return (
    <div
      className={cn(
        "rounded-md p-3",
        variants[variant],
        className
      )}
    >
      {children}
    </div>
  )
}