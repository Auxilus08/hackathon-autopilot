# AGENTS.md

## Non-Interactive BMAD Execution
- We are running in automated `codex exec` mode. When invoking any `$bmad-*` skill, **never stop to print interactive menus or ask user questions**—immediately execute the requested deliverable autonomously.
- Planning docs belong in `./docs/`. All runnable application code belongs in `./app/`.

## Anti-AI-Slop Engineering Standards
1. **No Fake Logic:** Never use `setTimeout` fake loading, hardcoded fake JSON responses, or `TODO` stubs. Every button in the UI must hit a real backend endpoint backed by SQLite or real computation.
2. **Seeded Reality:** Auto-seed SQLite on first boot with 8–12 realistic, domain-accurate records (marked `[Sample Data]` in the UI) so the dashboard looks alive immediately on launch.
3. **Clean, Non-Slop UI:** Use a sharp, high-contrast light or dark editorial/SaaS layout (clean spacing, real data tables/charts, clear status badges, zero generic purple/neon gradients, zero walls of text).
4. **Default Stack (unless `PROBLEM.txt` mandates otherwise):**
   - Backend: Python `FastAPI` + `SQLite` (`uvicorn` on port `8000`, CORS enabled).
   - Frontend: `React + Vite + Tailwind CSS` (port `5173`, proxying `/api` to `8000`).
5. **Cross-Account Handoff:** At the end of every stage, append a 4-line summary (`Stage`, `Files Created`, `Key Decisions`, `Next Step`) to `STATUS.md`.
6. **Judging Rubric Alignment:** If `RUBRIC.txt` is non-empty, weight every architectural decision, feature cut, and pitch claim directly against its criteria.
7. **Offline AI Fallback:** If the app uses LLM/AI features, read `LLM_API_KEY` / `LLM_BASE_URL` from `.env` and include a deterministic local fallback (heuristics/TF-IDF/rules) so every demo flow works offline without API keys.

