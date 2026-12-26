/* ==========================================================================
   Agent Blackbox — Button Component
   Variant-rich, accessible, themable button for the full product.
   Usage: <Button variant="default" size="lg">Run Agent</Button>
   ========================================================================== */

import * as React from "react"

/** All possible button variants */
export type ButtonVariant =
  | "default"
  | "destructive"
  | "secondary"
  | "outline"
  | "ghost"
  | "link"

/** All possible button sizes */
export type ButtonSize = "default" | "sm" | "lg" | "icon"

/** Button HTML attributes passed through (excluding internal ones) */
export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  asChild?: boolean
  variant?: ButtonVariant
  size?: ButtonSize
  className?: string
}

/** Core button component */
export function Button({
  variant = "default",
  size = "default",
  asChild = false,
  className,
  ...props
}: ButtonProps) {
  // Component variant styles (Tailwind utility classes)
  const variantStyles = {
    default:
      "bg-accent text-white hover:bg-accent/90",
    destructive:
      "bg-error text-white hover:bg-error/90",
    secondary:
      "bg-panel text-white hover:bg-panel/90",
    outline:
      "border border-text/60 text-text hover:bg-text/5",
    ghost:
      "hover:bg-panel/50 hover:text-text",
    link:
      "underline underline-offset-4 hover no-underline",
  }

  // Size styles
  const sizeStyles = {
    default:
      "h-10 px-4 py-2 text-sm rounded-md",
    sm:
      "h-8 px-3 text-xs rounded-md",
    lg:
      "h-12 px-6 text-base rounded-md",
    icon:
      "h-10 w-10 rounded-md",
  }

  const classes = [
    // Base styles (must come first for proper cascade)
    "inline-flex items-center justify-center rounded-md transition-colors",
    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
    "focus-visible:ring-offset-2",

    // Variant
    variantStyles[variant],

    // Size
    sizeStyles[size],

    // Optional custom class
    className,
  ]

  if (asChild) {
    const child = React.Children.only(props.children)
    return <span {...props}>{child}</span>
  }

  return <button className={cn(...classes)} {...props} />
}