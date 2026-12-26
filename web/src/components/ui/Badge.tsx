import { cn } from "../../lib/utils";

export function Badge({
  children,
  tone = "muted",
  className,
}: {
  children: React.ReactNode;
  tone?: "muted" | "green" | "amber" | "red" | "accent";
  className?: string;
}) {
  const tones = {
    muted: "border-border text-muted bg-surface",
    green: "border-green/40 text-green bg-green/10",
    amber: "border-amber/40 text-amber bg-amber/10",
    red: "border-red/40 text-red bg-red/10",
    accent: "border-accent/40 text-accent bg-accent/10",
  } as const;
  return (
    <span className={cn("inline-flex items-center rounded-full border px-2.5 py-1 text-[11px] font-medium uppercase tracking-[0.08em]", tones[tone], className)}>
      {children}
    </span>
  );
}
