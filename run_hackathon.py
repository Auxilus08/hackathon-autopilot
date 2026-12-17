import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

STATE_FILE = Path("PIPELINE_STATE.json")
PROBLEM_FILE = Path("PROBLEM.txt")
SKILLS_DIR = Path(".agents/skills")


def find_skill(role: str) -> str:
    """Matches exact role token in .agents/skills/ (e.g., 'pm' -> '$bmad-pm')."""
    if SKILLS_DIR.exists():
        pattern = re.compile(rf"(^|[-_]){re.escape(role)}($|[-_])", re.IGNORECASE)
        matches = sorted(
            p.name for p in SKILLS_DIR.iterdir()
            if p.is_dir() and pattern.search(p.name)
        )
        if matches:
            return f"${matches[0]}"
    return f"$bmad-{role}"


def build_stages():
    analyst = find_skill("analyst")
    pm = find_skill("pm")
    architect = find_skill("architect")
    sm = find_skill("sm")
    dev = find_skill("dev")
    qa = find_skill("qa")

    return [
        (
            "01_analyst_research",
            f"Use {analyst} (non-interactive mode: do not show menus). Read `PROBLEM.txt`. "
            "Research the problem domain, existing competitors, real public APIs/datasets, and the #1 technical bottleneck. "
            "Write a crisp, high-signal Project Brief to `docs/01_project_brief.md` and update `STATUS.md`."
        ),
        (
            "02_pm_solutions",
            f"Use {pm} (non-interactive mode). Read `PROBLEM.txt` and `docs/01_project_brief.md`. "
            "Design 3 distinct product directions (1. High-Polish Core Winner, 2. Deep-Tech/AI Edge, 3. 10x UX Wildcard) "
            "with concrete user flows and demo moments. Save the draft PRD to `docs/02_prd_options.md` and update `STATUS.md`."
        ),
        (
            "03_architect_critique",
            f"Use {architect} (non-interactive mode). Read `docs/02_prd_options.md`. Act as a ruthless hackathon judge "
            "and staff engineer: red-team all 3 options for 3 AM failure modes, flaky Wi-Fi/API fragility, and 'wrapper' slop. "
            "Pick ONE winning architecture, lock a strict 3-feature P0 MVP scope, and write exact DB schema + REST API contracts "
            "to `docs/03_architecture_and_critique.md`. Update `STATUS.md`."
        ),
        (
            "04_sm_roadmap",
            f"Use {sm} (non-interactive mode). Read `docs/03_architecture_and_critique.md`. Create an hour-by-hour build "
            "roadmap and 4 numbered implementation stories (Story 1: Backend & Seed DB, Story 2: Core Engine/Scoring/AI Logic, "
            "Story 3: Frontend UI & Live Wiring, Story 4: Demo Hardening) with testable acceptance criteria in "
            "`docs/04_roadmap_and_stories.md`. Update `STATUS.md`."
        ),
        (
            "05_dev_backend",
            f"Use {dev} (non-interactive mode). Read `docs/03_architecture_and_critique.md` and `docs/04_roadmap_and_stories.md`. "
            "Inside `./app/backend`, build the complete FastAPI + SQLite backend implementing Stories 1 & 2, including auto-seeded "
            "realistic demo data on startup. Create a virtual environment, install dependencies, start the server briefly, "
            "and run `curl` checks proving every endpoint returns real HTTP 200 JSON. Update `STATUS.md`."
        ),
        (
            "06_dev_frontend",
            f"Use {dev} (non-interactive mode). Read `docs/04_roadmap_and_stories.md` and inspect `./app/backend`. "
            "Inside `./app/frontend`, scaffold React + Vite + Tailwind and implement Story 3: a clean, high-craft UI "
            "(no AI gradient slop) wired to every real backend endpoint. Run `npm run build` and verify zero errors. "
            "Update `STATUS.md`."
        ),
        (
            "07_qa_and_pitch",
            f"Use {qa} (non-interactive mode). Read `docs/04_roadmap_and_stories.md` and run an end-to-end verification "
            "of `./app` (boot backend + frontend, test every user flow, fix any runtime/CORS/build bugs). "
            "Create 1-command startup scripts (`./app/start.sh` and `./app/start.bat`) + `./app/README.md`, and write "
            "a 60-second Demo Day pitch + offline fallback plan in `docs/07_demo_pitch.md`. Update `STATUS.md`."
        ),
    ]


def main():
    Path("docs").mkdir(exist_ok=True)
    Path("app").mkdir(exist_ok=True)

    if len(sys.argv) > 1:
        PROBLEM_FILE.write_text(" ".join(sys.argv[1:]).strip() + "\n", encoding="utf-8")

    if not PROBLEM_FILE.exists() or not PROBLEM_FILE.read_text(encoding="utf-8").strip():
        print('Usage: python run_hackathon.py "Paste your exact hackathon problem statement here"')
        sys.exit(1)

    codex_bin = shutil.which("codex") or shutil.which("codex.cmd")
    if not codex_bin:
        print("Error: 'codex' CLI not found on PATH. Install Codex CLI and run `codex login` first.")
        sys.exit(1)

    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {"completed": []}

    for stage_id, prompt in build_stages():
        if stage_id in state["completed"]:
            print(f"[SKIP] {stage_id} already complete.")
            continue

        print(f"\n==================== RUNNING {stage_id} ====================")
        print(f"Prompt: {prompt}\n")

        # --search goes BEFORE `exec` in Codex CLI; --full-auto enables unattended workspace edits
        res = subprocess.run([codex_bin, "--search", "exec", "--full-auto", prompt])

        if res.returncode != 0:
            print(f"\n[PAUSED at {stage_id}] Likely hit ChatGPT Go usage cap or CLI error.")
            print("Switch Go IDs and resume cleanly:")
            print("  1. codex logout && codex login")
            print("  2. python run_hackathon.py")
            sys.exit(res.returncode)

        state["completed"].append(stage_id)
        STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        subprocess.run(["git", "add", "."], check=False)
        subprocess.run(["git", "commit", "-m", f"Complete {stage_id}"], check=False)

    print("\nAUTOPILOT COMPLETE! Run `./app/start.sh` (or `start.bat`) and review `./docs/07_demo_pitch.md`.")


if __name__ == "__main__":
    main()
