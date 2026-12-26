import * as React from "react";
import { cn } from "../../lib/utils";

export type ButtonVariant = "default" | "destructive" | "secondary" | "outline" | "ghost";
export type ButtonSize = "default" | "sm" | "lg" | "icon";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
}

const variantStyles: Record<ButtonVariant, string> = {
  default: "bg-accent text-[#0b0e14] hover:bg-accent/90 shadow-sm",
  destructive: "bg-red text-white hover:bg-red/90",
  secondary: "bg-surface text-text hover:bg-overlay border border-border",
  outline: "border border-border bg-transparent text-text hover:bg-panel",
  ghost: "bg-transparent text-muted hover:bg-panel hover:text-text",
};

const sizeStyles: Record<ButtonSize, string> = {
  default: "h-10 px-4 py-2 text-sm rounded-md",
  sm: "h-8 px-3 text-xs rounded-md",
  lg: "h-11 px-6 text-sm rounded-md",
  icon: "h-10 w-10 rounded-md",
};

export function Button({
  variant = "default",
  size = "default",
  className,
  type = "button",
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      className={cn(
        "inline-flex items-center justify-center gap-2 font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/60 focus-visible:ring-offset-2 focus-visible:ring-offset-bg disabled:pointer-events-none disabled:opacity-50",
        variantStyles[variant],
        sizeStyles[size],
        className
      )}
      {...props}
    />
  );
}
