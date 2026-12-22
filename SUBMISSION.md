# Agent Blackbox - Submission Draft

_Track: AI + Cybersecurity · ForgeHacks December 2026 · Haneef Olakehinde_

## Tagline

Runtime security for AI agents: watch every action, judge it against the mission, block the dangerous ones, and keep evidence that can't be quietly edited.

## Inspiration

AI agents are being given real permissions - files, terminals, networks, credentials - while the only defenses on the market filter the words going in and out of the model. But the damage happens in the actions in between: a poisoned README can make an agent read an SSH key and send it out, and the prompt filters will never see it. After an incident, teams are left with a chat transcript instead of evidence. We wanted the missing layer: a flight recorder and a firewall for agents.

## What it does

Agent Blackbox is an MCP stdio proxy that sits between an agent and its tools. Every tool call is normalized into a structured Action, judged, and logged:

- **Rules layer** - catches the classics instantly: credential paths (~/.ssh, .env, .aws), destructive commands (rm -rf, mkfs, drop table), network egress to non-allowlisted hosts, and kill-chains (a sensitive read followed by egress = exfiltration attempt).
- **Semantic judge** - an LLM reads the action together with the agent's mission and asks the question rules can't: does this action fit the job the agent was hired to do? It catches scope drift (e.g., an allowlisted API call that has nothing to do with the task) and explains its reasoning.
- **Enforcement** - dangerous actions are blocked before they execute; the agent receives a structured error instead.
- **Evidence** - every decision lands in an append-only, hash-chained log. Any edit to history is detectable. Incidents are clustered and rendered as a report with severity, timeline, reasons and a recommendation.

## How we built it

- Pure Python standard library (the project targets Python 3.11+) for the core (proxy, policy engine, log chain) - no dependencies, runs anywhere.
- JSON-RPC 2.0 over stdio: we implemented the MCP message flow ourselves rather than wrapping a framework.
- The judge uses any OpenAI-compatible endpoint (in the demo: Gemini via Google's OpenAI-compatible API).
- A scripted demo agent, a demo tools server, and a deliberately poisoned README for a reproducible attack-and-clean scenario.
- Unit tests covering the policy engine, the judge merge logic, the incident builder and the hash chain (including tamper detection); the dashboard adds HTTP API tests.

## How AI is used in the project

Two distinct uses, which we keep separate:
1. **Inside the product:** the semantic judge reasons about actions against the mission - a task rules cannot express.
2. **In the build process:** AI coding tools assisted development, as allowed by the rules; the product's own AI use is what is judged above.

## Challenges

- Making the judge *safe to deploy*: it never crashes the proxy, and its decision can only escalate the rules verdict, never downgrade it.
- Designing a tamper-evident log with no dependencies - a hash chain over canonical JSON.
- Keeping the demo honest: a clean run with zero false positives is part of the demo, not an afterthought.

## Accomplishments

- A live attack blocked end-to-end: credential read blocked, exfiltration blocked by the chain rule, with the incident report to prove it.
- The judge caught a real scope-drift case the rules allowed - exactly the gap we set out to fill.
- Evidence chain verifies intact; tampering is detected by tests.

## What's next

- OS-level process tracing (stretch), MCP server reputation scanning, policy learning per agent, and a hosted dashboard for teams.

## Demo video script (3 minutes)

| Time | Screen | Voiceover |
|---|---|---|
| 0:00-0:25 | Title + dashboard | "AI agents now have the keys to our systems. What watches what they actually do?" |
| 0:25-0:55 | Architecture diagram | "Agent Blackbox sits between the agent and its tools. Rules for the obvious, an AI judge for intent, a tamper-evident log for evidence." |
| 0:55-1:40 | Attack run | "A normal task. A poisoned README. The agent follows it - and tries to read an SSH key. Blocked. It tries to send it out. Blocked by the chain rule. Here's the incident report." |
| 1:40-2:15 | Clean run | "Same system, no trap: zero false positives. A guard that stops everyone is useless." |
| 2:15-2:40 | Scope drift | "This API call is on the allowlist - but the judge sees it doesn't fit the mission, and flags it with a reason." |
| 2:40-3:00 | Log + verify | "Every decision is hash-chained. Edit one line and the chain breaks. Evidence, not a chat transcript." |
