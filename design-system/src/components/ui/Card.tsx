/* ==========================================================================
   Agent Blackbox — Card Component
   Simple container with optional title, children, and action footer.
   Usage:
     <Card title="Statistics">
       <p>Some content</p>
       <Card.Action label="View Details">...</Card.Action>
     </Card>
   ========================================================================== */

import * as React from "react"

/** Card content props */
export interface CardProps {
  title?: React.ReactNode
  children: React.ReactNode
  className?: string
  action?: {
    label: string
    onClick: () => void
    variant?: "default" | "destructive"
  }
}

/** Card component */
export function Card({title, children, className, action}: CardProps) {
  return (
    <div
      className={cn(
        "bg-panel border border-border rounded-lg p-6",
        "shadow-sm",
        className
      )}
    >
      {title !== undefined && (
        <h3 className="text-sm font-medium mb-4">{title}</h3>
      )}
      <div className="space-y-4">{children}</div>
      {action && (
        <div className="mt-4">
          <button
            onClick={action.onClick}
            className={cn(
              "text-sm text-accent hover underline",
              action.variant === "destructive" && "text-error"
            )}
          >
            {action.label}
          </button>
        </div>
      )}
    </div>
  )
}

/** Card.Action — simple action button slot */
export function CardAction({
  label,
  onClick,
  variant = "default",
}: { label: string; onClick: () => void; variant?: "default" | "destructive" }) {
  return (
    <button
      onClick={onClick}
      className={cn(
        "text-sm",
        variant === "destructive" && "text-error",
        "underline underline-offset-4 hover"
      )}
    >
      {label}
    </button>
  )
}