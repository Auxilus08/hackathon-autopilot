# AGENTS.md

## Hackathon Autopilot Rules
- Never stop at planning docs unless the current stage explicitly asks for a doc.
- Always build runnable, tested code inside `./app` with clear setup commands in `./app/README.md`.
- Prefer fast, zero-config local stacks by default: Python (FastAPI + SQLite) or Node/Express backend + React/Vite or Next.js frontend.
- Never fake core logic with silent dummy data; if sample/seed data is needed for a live demo, auto-seed a real local database and label sample records clearly.
- Keep responses concise and log a 3-line summary of what changed to `STATUS.md` at the end of every stage.

