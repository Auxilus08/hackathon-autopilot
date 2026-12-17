import json
import shutil
import subprocess
import sys
from pathlib import Path

STATE_FILE = Path("PIPELINE_STATE.json")
PROBLEM_FILE = Path("PROBLEM.txt")

STAGES = [
    (
        "01_research",
        "Read PROBLEM.txt. Use web search if available to research existing solutions, public APIs, datasets, and the #1 technical bottleneck. Save a crisp report to docs/01_research.md."
    ),
    (
        "02_solutions",
        "Read PROBLEM.txt and docs/01_research.md. Design 3 distinct product architectures (Safe Winner, AI/Deep-Tech Edge, 10x UX Wildcard) with exact tech stacks and core user flows. Save to docs/02_solutions.md."
    ),
    (
        "03_critique",
        "Act as a strict hackathon judge and principal engineer. Read docs/02_solutions.md, red-team every option for 3 AM failure modes, Wi-Fi fragility, and 'wrapper' clichés, choose ONE winning architecture, and lock a 3-feature P0 MVP scope. Save to docs/03_critique.md."
    ),
    (
        "04_roadmap",
        "Read docs/03_critique.md. Write an hour-by-hour build roadmap, exact directory tree, API contracts, and DB schema in docs/04_roadmap.md."
    ),
    (
        "05_scaffold_and_backend",
        "Read docs/03_critique.md and docs/04_roadmap.md. Inside ./app, initialize the project, install dependencies, build the complete backend + database/seed data, and verify the server starts cleanly."
    ),
    (
        "06_frontend_and_integration",
        "Read docs/04_roadmap.md and inspect ./app. Build the complete frontend UI, connect all API endpoints end-to-end, and verify the full build compiles without errors."
    ),
    (
        "07_harden_and_pitch",
        "Test ./app end-to-end, fix any runtime bugs, create a 1-command run script (start.sh and start.bat) + ./app/README.md, and write a 60-second Demo Day pitch + backup demo plan in docs/07_pitch.md."
    ),
]

def main():
    if len(sys.argv) > 1:
        PROBLEM_FILE.write_text(" ".join(sys.argv[1:]), encoding="utf-8")

    if not PROBLEM_FILE.exists() or not PROBLEM_FILE.read_text(encoding="utf-8").strip():
        print('Usage: python run_hackathon.py "Paste your problem statement here"')
        sys.exit(1)

    codex_bin = shutil.which("codex") or shutil.which("codex.cmd")
    if not codex_bin:
        print("Error: 'codex' CLI not found in PATH. Install Codex CLI first.")
        sys.exit(1)

    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {"completed": []}

    for stage_id, prompt in STAGES:
        if stage_id in state["completed"]:
            print(f"[SKIP] {stage_id} already completed.")
            continue

        print(f"\n==================== RUNNING {stage_id} ====================")
        cmd = [codex_bin, "exec", "--full-auto", "--search", prompt]
        res = subprocess.run(cmd)

        if res.returncode != 0:
            print(f"\n[PAUSED at {stage_id}] Likely hit ChatGPT Go quota or CLI error.")
            print("1. Run: codex logout && codex login   (switch to your next Go ID)")
            print("2. Run: python run_hackathon.py      (resumes from this exact stage)")
            sys.exit(res.returncode)

        state["completed"].append(stage_id)
        STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        subprocess.run(["git", "add", "."], check=False)
        subprocess.run(["git", "commit", "-m", f"Complete {stage_id}"], check=False)

    print("\nALL STAGES COMPLETE! Check ./app for your working product and ./docs for your roadmap & pitch.")

if __name__ == "__main__":
    main()

