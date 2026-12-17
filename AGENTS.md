# AGENTS.md

## Hackathon Autopilot Rules
- Always invoke the `$bmad-*` skill specified in the prompt and follow its `SKILL.md` workflow.
- Planning docs belong in `./docs/`. All runnable code, dependencies, and startup scripts belong in `./app/`.
- Default fast stack (unless `PROBLEM.txt` mandates otherwise): Python (`FastAPI` + `SQLite` with auto-seeded demo data) + `React + Vite + Tailwind`.
- Zero silent mocks: execute real local API calls; badge any pre-seeded DB records `[Sample Data]` in the UI.
- At the end of every stage, append a 4-line summary (`Stage`, `Files Created`, `Key Decisions`, `Next Step`) to `STATUS.md`.
