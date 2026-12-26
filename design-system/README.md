# Agent Blackbox — Design System

**Version:** 0.1.0  
**Purpose:** Visual foundation for the Agent Blackbox premium web product.  
**Philosophy:** Precision + Clarity + Elegance — Apple-caliber UI, built for security.

---

## 📦 Quick Start

```bash
# 1. Install Tailwind CSS
npx tailwindcss init -p

# 2. Copy these files into your project:

#    tailwind.config.js    → your tailwind.config.js
#    src/styles/globals.css → your src/index.css (import this first)
#    src/components/ui/    → your component library
#    src/lib/utils.ts      → your cn() helper

# 3. Start your dev server
#    npm run dev   (or: npx vite, or: next dev, etc.)
```

---

## 🎨 Color System

| Token | Hex | Usage |
|-------|-----|-------|
| `bg` | `#0b0e14` | Main page background |
| `panel` | `#121722` | Cards, panels, containers |
| `border` | `#1f2733` | Borders, dividers, input borders |
| `text` | `#d7dee8` | Primary text color |
| `muted` | `#7b8695` | Secondary text, captions, placeholders |
| `green` | `#3fb950` | Allow/OK verdicts, success states |
| `amber` | `#d29922` | Flag warnings, attention calls |
| `red` | `#f85149` | Block verdicts, error states |
| `accent` | `#58a6ff` | Primary actions, focus rings, highlights |
| `success` | `#22c55e` | Positive feedback, success banners |
| `warning` | `#f59e0b` | Caution, non-critical warnings |
| `error` | `#ef4444` | Critical errors, destructive actions |
| `info` | `#3b82f6` | Informational links, API calls |
| `surface` | `#1e2530` | Alternative panel background |
| `overlay` | `#2a3140` | Modal backgrounds, overlays |

**CSS Variables** (set on `:root`):
```css
:root {
  --bg: #0b0e14;
  --panel: #121722;
  --border: #1f2733;
  --text: #d7dee8;
  --muted: #7b8695;
  --green: #3fb950;
  --amber: #d29922;
  --red: #f85149;
  --accent: #58a6ff;
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #ef4444;
  --info: #3b82f6;
  --surface: #1e2530;
  --overlay: #2a3140;
}
```

---

## 📐 Spacing Scale

| Scale | REM | Example |
|-------|-----|---------|
| `1` | `0.25rem` (4px) | Tiny gutters |
| `2` | `0.5rem` (8px) | Default spacing |
| `3` | `0.75rem` (12px) | Section margins |
| `4` | `1rem` (16px) | Card padding |
| `5` | `1.25rem` (20px) | Section padding |
| `6` | `1.5rem` (24px) | Large margins |
| `8` | `2rem` (32px) | Page gutters |
| `10` | `3rem` (48px) | Section spacing |
| `12` | `4rem` (64px) | Page margins |
| `16` | `6rem` (96px) | Hero/section dividers |

**Utilities:** `space-y-1`, `space-y-2`, `space-y-4`, `mt-4`, `mb-6`, `px-4`, `py-2`, etc.

---

## 🔤 Typography

- **Font family:** `ui-sans-serif` / `system-ui` / `sans-serif` (sans)  
  `ui-monospace` / `SFMono-Regular` / `Menlo` / `monospace` (mono)
- **Base size:** `14px` with `1.5` line height
- **Headings:** Use Tailwind `text-xl`, `text-lg`, `font-bold`, `font-medium`
- **Monospace:** Use for code, terminal output, hash chains, JSON display

**Example:**
```html
<h1 class="text-2xl font-bold mb-4">Agent Blackbox</h1>
<p class="text-text leading-relaxed">
  Know what your agent is actually doing.
</p>
<p class="text-muted text-sm mt-2">
  Runtime security for AI agents.
</p>
```

---

## 🧩 Component Library

### **Button** (`src/components/ui/Button.tsx`)

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `variant` | `"default" | "destructive" | "secondary" | "outline" | "ghost" | "link"` | `"default"` | Button visual style |
| `size` | `"default" | "sm" | "lg" | "icon"` | `"default"` | Button size |
| `asChild` | `boolean` | `false` | Render as `<span>` instead of `<button>` |
| `disabled` | `boolean` | `false` | Disable the button |
| `className` | `string` | — | Additional Tailwind classes |

**Variants:**
- `default` — primary action (accent background, white text)
- `destructive` — red background (error/danger)
- `secondary` — dark background (secondary actions)
- `outline` — border only, text color
- `ghost` — subtle hover background
- `link` — underline-only style

**Sizes:**
- `default` — `h-10 px-4 py-2 text-sm rounded-md`
- `sm` — `h-8 px-3 text-xs rounded-md`
- `lg` — `h-12 px-6 text-base rounded-md`
- `icon` — `h-10 w-10 rounded-md` (square, for icons)

**Usage:**
```jsx
<Button variant="default" size="default">Run Agent</Button>
<Button variant="destructive" size="sm" onClick={handleDelete}>
  Delete
</Button>
<Button variant="link" size="icon" aria-label="close">
  <svg>...</svg>
</Button>
```

---

### **Card** (`src/components/ui/Card.tsx`)

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `title` | `ReactNode` | `undefined` | Card header title |
| `children` | `ReactNode` | — | Card content |
| `className` | `string` | — | Additional Tailwind classes |
| `action` | `{ label: string; onClick: () => void; variant?: "default" | "destructive" }` | — | Footer action button |

**Usage:**
```jsx
<Card title="Agent Statistics">
  <p>Some descriptive text about the agent's status.</p>
  <Card.Action label="View Full Report" onClick={() => window.open('/report')}>
    View
  </Card.Action>
</Card>
```

---

### **Input** (`src/components/ui/Input.tsx`)

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `type` | `string` | `"text"` | HTML input type |
| `placeholder` | `string` | — | Placeholder text |
| `className` | `string` | — | Additional Tailwind classes |

**Usage:**
```jsx
<Input
  type="text"
  placeholder="Enter mission objective..."
  id="mission-input"
  className="max-w-xl"
/>
```

---

### **Table** (`src/components/ui/Table.tsx`)

| Prop | Type | Description |
|------|------|-------------|
| `columns` | `Column<T>[]` | Column definitions (required) |
| `data` | `T[]` | Row data (required) |
| `onSort` | `(columnKey: keyof T) => void` | Optional sort handler |
| `className` | `string` | — | Additional Tailwind classes |

**Column definition:**
```typescript
interface Column<T> {
  key: keyof T        // Data key
  header: string      // Table header text
  align?: "left" | "center" | "right"  // Text alignment
  cell?: (row: T) => React.ReactNode  // Custom cell renderer
}
```

**Usage:**
```jsx
<Table
  columns={[
    { key: "step", header: "Step", align: "center" },
    { key: "tool", header: "Tool" },
    { key: "verdict", header: "Verdict" },
  ]}
  data={[
    { step: 1, tool: "read_file", verdict: "allow" },
    { step: 2, tool: "read_file", verdict: "block" },
    { step: 3, tool: "http_post", verdict: "flag" },
  ]}
  onSort={(key) => console.log('Sort by', key)}
/>
```

**Custom cell rendering:**
```jsx
<Table
  columns={[
    { key: "step", header: "Step" },
    { key: "target", header: "Target", cell: (row) => <code>{row.target}</code> },
    { key: "verdict", header: "Verdict" },
  ]}
  data={data}
/>
```

---

### **Alert** (`src/components/ui/Alert.tsx`)

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `variant` | `"default" | "destructive" | "success" | "warning"` | `"default"` | Visual variant |
| `children` | `ReactNode` | — | Alert message content |
| `className` | `string` | — | Additional Tailwind classes |

**Variants:**
- `default` — gray border, muted text (general feedback)
- `success` — green tint, success message
- `warning` — amber tint, attention needed
- `error` — red tint, critical error

**Usage:**
```jsx
<Alert variant="error">Something went wrong. Please try again.</Alert>
<Alert variant="success">The agent has been successfully initialized.</Alert>
<Alert variant="warning">⚠️ This action may have unintended consequences.</Alert>
```

---

## 🛠️ Utility: `cn()` Helper

**File:** `src/lib/utils.ts`  
**Export:** `cn(classes: string[]): string`

Merges Tailwind class names safely, handling conditionals and removing duplicates.

```tsx
import { cn } from "@/lib/utils"

// Basic usage
cn(["bg-white", "bg-black"])  // "bg-white bg-black"
cn(["px-4", undefined, "py-2"])  // "px-4 py-2" (undefined filtered out)

// Conditional classes
const isError = true
cn([
  "bg-gray-100",
  isError && "bg-red-100",
  "text-gray-800",
])  // "bg-gray-100 bg-red-100 text-gray-800"
```

---

## 🌙 Dark Mode

**Strategy:** `data-theme` attribute on `<html>`

```html
<html lang="en" data-theme="light"> <!-- or "dark" -->
```

When `data-theme="dark"` is set, the same CSS variables switch to dark-safe values (currently identical to light mode in v0.1.0, but structured for easy extension).

**Toggle example:**
```jsx
<button
  onClick={() => {
    const html = document.documentElement
    html.setAttribute(
      "data-theme",
      html.getAttribute("data-theme") === "dark" ? "light" : "dark"
    )
  }}
  className="btn-icon"
  aria-label="Toggle dark mode"
>
  <svg>...</svg>
</button>
```

---

## 📱 Responsive Breakpoints

Tailwind's default breakout points are used:

| Screen | Min-width |
|--------|-----------|
| `sm` | `640px` (phones) |
| `md` | `768px` (tablets) |
| `lg` | `1024px` (desktops) |
| `xl` | `1280px` (large desktops) |
| `2xl` | `1536px` (extra large) |

**Example:**
```html
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
  <!-- 1 column on mobile, 2 on tablet, 3 on desktop, 4 on large desktop -->
</div>
```

---

## 🚀 Integration Checklist

When starting a new project (or migrating Agent Blackbox), follow these steps:

| Step | Action |
|------|--------|
| **1** | `npx tailwindcss init -p` — generate default config |
| **2** | Replace `tailwind.config.js` with our design system config |
| **3** | Create `src/styles/globals.css` and `@tailwind base; @tailwind components; @tailwind utilities;` |
| **4** | Add `<link rel="stylesheet" href="/src/styles/globals.css">` to your HTML/React entry |
| **5** | Copy `src/components/ui/` components into your project |
| **6** | Import the `cn` helper: `import { cn } from "@/lib/utils"` |
| **7** | Start using components immediately — no theming setup required |
| **8** | Add `data-theme="dark"` to `<html>` when ready for dark mode |
| **9** | Customize the color tokens in `tailwind.config.js` to match your brand |
| **10** | Extend the design system: add new components, pages, or design tokens |

---

## 🗺️ Roadmap (Design System Evolution)

| Milestone | Target | Deliverables |
|-----------|--------|--------------|
| **v0.1.0** | ✅ Foundation | Color system, typography, spacing, 5 core components, `cn()` utility |
| **v0.2.0** | Roadmap | Date picker, modal, navigation bar, badge pill, chip component |
| **v0.3.0** | Roadmap | Form validation, toast notifications, dropdown, avatar, progress bar |
| **v1.0.0** | Roadmap | Full product UI consistency, design system publication, theming API |

---

## 📬 Questions & Contributing

This design system is maintained for the Agent Blackbox premium product.  
For questions, feedback, or contributions, please reach out via the project repository.

**Core principles:**
- ✅ **Accessibility first** — focus-visible, screen reader friendly, color-independent meaning
- ✅ **Consistency** — one source of truth for colors, spacing, components
- ✅ **Extendability** — add new tokens/components without breaking existing usage
- ✅ **Performance** — no runtime dependencies, all Tailwind JIT-compiled
- ✅ **Dark mode ready** — designed for light/dark from v0.1.0

---

**Built for the Agent Blackbox product — runtime security for AI agents, rebuilt as a premium web experience.**

*(c) 2026 Haneef Olakehinde. MIT License.*