/* ==========================================================================
   Agent Blackbox — Input Component
   Labeled form input with proper spacing and focus states.
   Usage: <Input type="text" placeholder="Mission..."></Input>
   ========================================================================== */

import * as React from "react"

/** Input HTML attributes extended with type/placeholder control */
export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  type?: string
  placeholder?: string
  className?: string
}

/** Input component */
export function Input({
  type = "text",
  placeholder,
  className,
  ...props
}: InputProps) {
  return (
    <div className="space-y-1">
      <label
        className="text-sm font-medium"
        htmlFor={props.id || undefined}
      >
        {props.id || ""}
      </label>
      <input
        type={type}
        placeholder={placeholder}
        className="block w-full rounded-md border-border px-3 py-2 text-sm shadow-sm focus:border-accent focus:ring-2 focus:ring-ring focus:ring-offset-2"
        {...props}
      />
    </div>
  )
}