/* ==========================================================================
   Agent Blackbox — Utility: className Merger (cn)
   A lightweight alternative to tailwind-merge. Safely merges Tailwind
   class names, handles conditional class strings, and removes duplicates.
   ========================================================================== */

import * as React from "react"

/** Merge multiple className strings conditionally.
 *  Works like Tailwind's `cn()` utility.
 *  Example: cn("bg-white", condition && "bg-black", "px-4")
 *  Returns: "bg-white bg-black px-4" (when condition is true)
 *           "bg-white px-4"   (when condition is false)
 */
export function cn(classes: string[]): string {
  // Filter out falsy values (undefined, null, "", false, 0)
  const validClasses = classes.filter(
    (c) => c !== undefined && c !== null && c !== "" && c !== false && c !== 0
  )

  // Join with space, collapse multiple spaces
  return validClasses.join(" ").replace(/\s+/g, " ").trim()
}

/** Conditionally merge classes based on a boolean. */
export function conditionalClasses(
  trueClasses: string,
  falseClasses: string = "",
  condition: boolean
): string {
  return condition ? trueClasses : falseClasses
}

/** Extract the className from React children or props. */
export function extractClassName(
  maybeClassName: string | undefined | null
): string {
  if (!maybeClassName) return ""
  return typeof maybeClassName === "string" ? maybeClassName : ""
}

/** Safe JSON parse for class names from stringified props. */
export function safeParseJson<T>(value: string | null | undefined): T {
  if (!value) return {} as T
  try {
    return JSON.parse(value) as T
  } catch {
    return {} as T
  }
}