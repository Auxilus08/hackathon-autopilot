import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

STATE_FILE = Path("PIPELINE_STATE.json")
PROBLEM_FILE = Path("PROBLEM.txt")
SKILLS_DIR = Path(".agents/skills")
STAGE_TIMEOUT_SEC = 900


def find_skill(role: str) -> str:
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
    analyst, pm, architect, sm, dev, qa = (
        find_skill(r) for r in ("analyst", "pm", "architect", "sm", "dev", "qa")
    )
    # Format: (stage_id, use_search, expected_output_path, prompt)
    return [
        (
            "01_analyst_research",
            True,
            "docs/01_project_brief.md",
            f"Use {analyst} (non-interactive mode: no menus). Read `PROBLEM.txt` (and `RUBRIC.txt` if non-empty). "
            "Research the domain, competitors, real public APIs/datasets, and the #1 technical bottleneck. "
            "Write a high-signal Project Brief to `docs/01_project_brief.md` and update `STATUS.md`."
        ),
        (
            "02_pm_solutions",
            False,
            "docs/02_prd_options.md",
            f"Use {pm} (non-interactive mode). Read `PROBLEM.txt`, `RUBRIC.txt`, and `docs/01_project_brief.md`. "
            "Design 3 distinct product directions (1. High-Polish Core Winner, 2. Deep-Tech/AI Edge, 3. 10x UX Wildcard) "
            "with concrete user flows and demo moments. Save draft PRD to `docs/02_prd_options.md` and update `STATUS.md`."
        ),
        (
            "03_architect_critique",
            False,
            "docs/03_architecture_and_critique.md",
            f"Use {architect} (non-interactive mode). Read `docs/02_prd_options.md` and `RUBRIC.txt`. Act as a ruthless "
            "hackathon judge and staff engineer: red-team all 3 options for 3 AM failure modes, flaky Wi-Fi/API risks, "
            "and 'wrapper' slop. Pick ONE winning architecture, lock a strict 3-feature P0 MVP scope, and write exact "
            "DB schema + REST API contracts to `docs/03_architecture_and_critique.md`. Update `STATUS.md`."
        ),
        (
            "04_sm_roadmap",
            False,
            "docs/04_roadmap_and_stories.md",
            f"Use {sm} (non-interactive mode). Read `docs/03_architecture_and_critique.md`. Create an hour-by-hour build "
            "roadmap and 4 numbered implementation stories (Story 1: Backend & Seed DB, Story 2: Core Engine/AI Logic, "
            "Story 3: Frontend UI & Live Wiring, Story 4: Demo Hardening) with testable acceptance criteria in "
            "`docs/04_roadmap_and_stories.md`. Update `STATUS.md`."
        ),
        (
            "05_dev_backend",
            False,
            "app/backend",
            f"Use {dev} (non-interactive mode). Read `docs/03_architecture_and_critique.md` and `docs/04_roadmap_and_stories.md`. "
            "Inside `./app/backend`, build the complete FastAPI + SQLite backend implementing Stories 1 & 2, including "
            "auto-seeded realistic demo data on startup and offline fallback logic if AI keys are absent. Install deps, "
            "run `curl` smoke tests proving every endpoint returns HTTP 200 JSON, and stop any background test server. "
            "Update `STATUS.md`."
        ),
        (
            "06_dev_frontend",
            False,
            "app/frontend",
            f"Use {dev} (non-interactive mode). Read `docs/04_roadmap_and_stories.md` and inspect `./app/backend`. "
            "Inside `./app/frontend`, scaffold React + Vite + Tailwind and implement Story 3: a clean, high-craft UI "
            "(zero generic purple/neon gradient slop) wired to every real backend endpoint. Run `npm run build` and verify "
            "zero errors. Update `STATUS.md`."
        ),
        (
            "07_qa_and_pitch",
            False,
            "docs/07_demo_pitch.md",
            f"Use {qa} (non-interactive mode). Read `docs/04_roadmap_and_stories.md` and run end-to-end verification of "
            "`./app` (boot backend + frontend, test every user flow, fix runtime/CORS/build bugs, then stop test servers). "
            "Create 1-command startup scripts (`./app/start.sh` and `./app/start.bat`) + `./app/README.md`, and write a "
            "60-second Demo Day pitch + 5 toughest Judge Q&A answers in `docs/07_demo_pitch.md`. Update `STATUS.md`."
        ),
    ]


def artifact_ready(path_str: str) -> bool:
    p = Path(path_str)
    if not p.exists():
        return False
    if p.is_file():
        return p.stat().st_size > 100
    if p.is_dir():
        return any(p.iterdir())
    return False


def main():
    parser = argparse.ArgumentParser(description="BMAD Hackathon Autopilot")
    parser.add_argument("problem", nargs="*", help="Hackathon problem statement")
    parser.add_argument("--redo", help="Re-run a specific stage ID (e.g., 06_dev_frontend)")
    args = parser.parse_args()

    Path("docs").mkdir(exist_ok=True)
    Path("app").mkdir(exist_ok=True)
    Path("RUBRIC.txt").touch(exist_ok=True)

    if args.problem:
        PROBLEM_FILE.write_text(" ".join(args.problem).strip() + "\n", encoding="utf-8")

    if not PROBLEM_FILE.exists() or not PROBLEM_FILE.read_text(encoding="utf-8").strip():
        print('Usage: python run_hackathon.py "Paste your exact hackathon problem statement here"')
        sys.exit(1)

    codex_bin = shutil.which("codex") or shutil.which("codex.cmd")
    if not codex_bin:
        print("Error: 'codex' CLI not found on PATH.")
        sys.exit(1)

    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {"completed": []}

    if args.redo:
        state["completed"] = [s for s in state["completed"] if s != args.redo]
        STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        for sid, _, out_path, _ in build_stages():
            if sid == args.redo:
                target = Path(out_path)
                if target.is_file():
                    target.unlink()
                elif target.is_dir():
                    shutil.rmtree(target)

    # Snapshot initial inputs so git clean never deletes PROBLEM.txt or RUBRIC.txt
    subprocess.run(["git", "add", "PROBLEM.txt", "RUBRIC.txt", "PIPELINE_STATE.json"], check=False)
    subprocess.run(["git", "commit", "-m", "Checkpoint inputs before run"], check=False)

    for stage_id, use_search, expected_output, prompt in build_stages():
        if stage_id in state["completed"]:
            print(f"[SKIP] {stage_id} already complete.")
            continue

        print(f"\n==================== RUNNING {stage_id} ====================\n")
        cmd = [codex_bin]
        if use_search:
            cmd.append("--search")
        cmd.extend(["exec", "--full-auto", prompt])

        try:
            res = subprocess.run(cmd, timeout=STAGE_TIMEOUT_SEC)
            failed = res.returncode != 0 or not artifact_ready(expected_output)
        except subprocess.TimeoutExpired:
            print(f"\n[TIMEOUT at {stage_id}] Exceeded {STAGE_TIMEOUT_SEC}s.")
            failed = True

        if failed:
            print(f"\n[PAUSED at {stage_id}] Quota hit, timeout, or missing output ({expected_output}).")
            print("Rolling back partial tracked + untracked changes...")
            subprocess.run(["git", "checkout", "--", "."], check=False)
            subprocess.run(["git", "clean", "-fd"], check=False)
            print("Switch Go IDs and resume cleanly:")
            print("  1. codex logout && codex login")
            print("  2. python run_hackathon.py")
            sys.exit(1)

        state["completed"].append(stage_id)
        STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        subprocess.run(["git", "add", "."], check=False)
        subprocess.run(["git", "commit", "-m", f"Complete {stage_id}"], check=False)

    print("\nAUTOPILOT COMPLETE! Run `./app/start.sh` (or `start.bat`) and review `./docs/07_demo_pitch.md`.")


if __name__ == "__main__":
    main()

