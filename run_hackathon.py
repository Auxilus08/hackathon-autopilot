import json
import shutil
import subprocess
import sys
from pathlib import Path

STATE_FILE = Path("PIPELINE_STATE.json")
PROBLEM_FILE = Path("PROBLEM.txt")
SKILLS_DIR = Path(".agents/skills")


def find_skill(keyword: str) -> str:
    """Finds the exact installed BMAD skill name in .agents/skills/ (e.g., $bmad-analyst)."""
    if SKILLS_DIR.exists():
        matches = sorted(
            p.name for p in SKILLS_DIR.iterdir()
            if p.is_dir() and keyword in p.name.lower()
        )
        if matches:
            return f"${matches[0]}"
    return f"the BMAD {keyword} skill in .agents/skills/"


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
            f"Use {analyst}. Read `PROBLEM.txt`. Use web search to research the problem domain, "
            "existing competitors, public APIs/datasets, and the #1 technical bottleneck. "
            "Write a structured BMAD Project Brief to `docs/01_project_brief.md` and update `STATUS.md`."
        ),
        (
            "02_pm_solutions",
            f"Use {pm}. Read `PROBLEM.txt` and `docs/01_project_brief.md`. Propose 3 distinct product approaches "
            "(1. Safe High-Polish Winner, 2. AI/Deep-Tech Edge, 3. 10x UX Wildcard) with user flows and tech stacks. "
            "Write the draft PRD to `docs/02_prd_options.md` and update `STATUS.md`."
        ),
        (
            "03_architect_critique",
            f"Use {architect}. Read `docs/02_prd_options.md`. Act as a ruthless hackathon judge and principal engineer: "
            "red-team all 3 options for 3 AM failure modes, flaky Wi-Fi/API risks, and 'thin wrapper' clichés. "
            "Select ONE winning architecture, lock a strict 3-feature P0 MVP scope, and write the full system design, "
            "DB schema, and API contracts to `docs/03_architecture_and_critique.md`. Update `STATUS.md`."
        ),
        (
            "04_sm_roadmap",
            f"Use {sm}. Read `docs/03_architecture_and_critique.md`. Create an hour-by-hour execution roadmap and "
            "4 numbered implementation stories (Story 1: Backend & Seed DB, Story 2: Core Logic/AI Engine, "
            "Story 3: Frontend UI & Wiring, Story 4: Demo Hardening) with strict acceptance criteria in "
            "`docs/04_roadmap_and_stories.md`. Update `STATUS.md`."
        ),
        (
            "05_dev_backend",
            f"Use {dev}. Read `docs/03_architecture_and_critique.md` and `docs/04_roadmap_and_stories.md`. "
            "Inside `./app`, initialize the project and fully implement Stories 1 & 2 (backend server, DB schema, "
            "auto-seeded realistic demo data, and all API routes). Install dependencies and run a smoke test confirming "
            "the backend boots and returns valid JSON. Update `STATUS.md`."
        ),
        (
            "06_dev_frontend",
            f"Use {dev}. Read `docs/04_roadmap_and_stories.md` and inspect `./app`. "
            "Implement Story 3 inside `./app`: build the complete, demo-ready frontend UI, connect every screen "
            "to the live backend endpoints, and verify the production build compiles cleanly. Update `STATUS.md`."
        ),
        (
            "07_qa_and_pitch",
            f"Use {qa}. Verify `./app` against every acceptance criterion in `docs/04_roadmap_and_stories.md` (Story 4). "
            "Fix any runtime or build bugs, create 1-command startup scripts (`./app/start.sh` and `./app/start.bat`) "
            "plus `./app/README.md`, and write a 60-second Demo Day pitch + offline backup demo guide in "
            "`docs/07_demo_pitch.md`. Update `STATUS.md`."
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
        res = subprocess.run([codex_bin, "exec", "--full-auto", "--search", prompt])

        if res.returncode != 0:
            print(f"\n[PAUSED at {stage_id}] Likely hit ChatGPT Go quota or CLI error.")
            print("Switch Go IDs and resume:")
            print("  1. codex logout && codex login")
            print("  2. python run_hackathon.py")
            sys.exit(res.returncode)

        state["completed"].append(stage_id)
        STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        subprocess.run(["git", "add", "."], check=False)
        subprocess.run(["git", "commit", "-m", f"Complete {stage_id}"], check=False)

    print("\nAUTOPILOT COMPLETE! Product is in ./app and roadmap/pitch are in ./docs/")


if __name__ == "__main__":
    main()
