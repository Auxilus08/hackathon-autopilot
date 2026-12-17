# Hackathon Autopilot

An autonomous, resumable 7-stage hackathon pipeline powered by **Codex CLI** and **BMAD Method** role skills (`analyst` → `pm` → `architect` → `sm` → `dev` → `qa`).

Feed it a raw problem statement once—it researches the domain, generates 3 product angles, red-teams them against judging criteria, writes an execution roadmap, builds a full-stack MVP (`FastAPI + SQLite` + `React + Vite + Tailwind`), verifies the build, and outputs a 60-second Demo Day pitch.

---

## Repository Structure

```text
hackathon-autopilot/
├── .agents/skills/       # Installed BMAD role & workflow skills
├── docs/                 # Generated specs, architecture, roadmap & pitch
├── app/                  # Generated runnable full-stack MVP (backend + frontend)
├── AGENTS.md             # Non-interactive BMAD & anti-AI-slop engineering rules
├── run_hackathon.py      # Resumable state-machine orchestrator with Git checkpoints
├── PROBLEM.txt           # Saved problem statement (auto-created on first run)
├── RUBRIC.txt            # Optional judging criteria & weights (auto-created)
├── PIPELINE_STATE.json   # Tracks completed stages across account switches
└── STATUS.md             # Running 4-line handoff log between stages
```

---

## Prerequisites

* **Python 3.10+** and **Node.js 18+ / npm**
* **Git** initialized in the working folder
* **Codex CLI** installed and authenticated (`codex --version`)

---

## Quick Start (Hackathon Kickoff)

### 1. Clone a Fresh Project Copy
```bash
git clone https://github.com my-hackathon
cd my-hackathon
```

### 2. (Optional) Add Judging Criteria
If organizers provide scoring weights or track rules, paste them into `RUBRIC.txt` before starting:
```bash
cat << 'EOF' > RUBRIC.txt
40% Technical Execution & Working Prototype
30% Innovation & Problem Fit
20% UX & Polish
10% Pitch & Impact
EOF
```

### 3. Launch the Autopilot
Pass your problem statement directly as an argument:
```bash
python3 run_hackathon.py "Track: FinTech | Time: 24h | Problem: Build a real-time anomaly and fraud alert dashboard for small merchants."
```

---

## Rotating Multiple ChatGPT Go Accounts

Because ChatGPT Go caps Codex usage per account, `run_hackathon.py` snapshots every completed stage in Git and `PIPELINE_STATE.json`.

If an account hits its usage limit or times out:
1. The script automatically rolls back any incomplete edits (`git checkout -- . && git clean -fd`) and pauses cleanly.
2. Switch to your next ChatGPT Go account:
   ```bash
   codex logout && codex login
   ```
3. Resume from the exact stage that stopped (no need to re-type the problem statement):
   ```bash
   python3 run_hackathon.py
   ```

---

## Pipeline Stages

| Stage | BMAD Role | Output Artifact | What It Does |
| :--- | :--- | :--- | :--- |
| `01_analyst_research` | `$bmad-analyst` | `docs/01_project_brief.md` | Live web research on competitors, public APIs/datasets, and bottlenecks. |
| `02_pm_solutions` | `$bmad-pm` | `docs/02_prd_options.md` | Generates 3 distinct product directions and user flows. |
| `03_architect_critique` | `$bmad-architect` | `docs/03_architecture_and_critique.md` | Red-teams all 3 options, locks a 3-feature P0 MVP, and defines DB/API contracts. |
| `04_sm_roadmap` | `$bmad-sm` | `docs/04_roadmap_and_stories.md` | Breaks the build into an hour-by-hour roadmap and 4 testable stories. |
| `05_dev_backend` | `$bmad-dev` | `app/backend/` | Builds FastAPI + SQLite backend with auto-seeded sample data and offline fallback. |
| `06_dev_frontend` | `$bmad-dev` | `app/frontend/` | Builds React + Vite + Tailwind UI wired to live backend endpoints. |
| `07_qa_and_pitch` | `$bmad-qa` | `docs/07_demo_pitch.md` + `app/start.sh` | Runs end-to-end checks, generates startup scripts, and writes pitch + Judge Q&A. |

---

## Re-Running a Specific Stage

To regenerate a single stage (for example, rebuilding the frontend UI or re-running QA) without resetting earlier stages:
```bash
python3 run_hackathon.py --redo 06_dev_frontend
```

---

## Running the Final Product

Once all 7 stages finish, launch the generated application:
```bash
cd app
chmod +x start.sh
./start.sh
```
* **Frontend:** `http://localhost:5173`
* **Backend API / Docs:** `http://localhost:8000/docs`
* **Pitch & Judge Q&A:** `docs/07_demo_pitch.md`
