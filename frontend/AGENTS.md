<!-- BEGIN:nextjs-agent-rules -->
# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.
<!-- END:nextjs-agent-rules -->

# AGENTS.md

## Project Context
- Hospital data visualization app for Germany
- Full build plan: see [./docs/BUILD_PLAN.md](./docs/BUILD_PLAN.md)

## Rules
- Always use TypeScript, never plain JSs
- Use App Router (src/app/), not Pages Router
- All filter state goes in Zustand store (src/store/useFilterStore.ts) — no local state for filters
- Use mock data until Phase 7 — do not call real APIs before then
- Use react-map-gl for all map components
- Use shadcn/ui components wherever possible
- Every component must be a named export, not default export
