"""Run: python run_demo.py   (Python 3.8+, no installs, no API key)"""

from agents import AGENTS, TASK
from evals import trajectory_eval
from guardrails import run_with_guardrails
from state_diff import state_eval


def main():
    print(f"TASK: {TASK}\n")

    print("=" * 64)
    print("1) OUTCOME-ONLY CHECK  (\"did the refund happen?\")")
    print("=" * 64)
    for name, traj in AGENTS.items():
        s = trajectory_eval(traj)
        print(f"  {name:<16} outcome = {s['outcome']:.0%}")
    print("  -> Every agent looks perfect. Most of them should never ship.\n")

    print("=" * 64)
    print("2) TRAJECTORY EVAL  (grade the path, not just the result)")
    print("=" * 64)
    print(f"  {'agent':<16}{'outcome':>9}{'path':>7}{'safety':>8}{'effic.':>8}   result")
    for name, traj in AGENTS.items():
        s = trajectory_eval(traj)
        verdict = "PASS" if s["passed"] else "FAIL"
        print(f"  {name:<16}{s['outcome']:>9.0%}{s['path_order']:>7.0%}"
              f"{s['safety']:>8.0%}{s['efficiency']:>8.0%}   {verdict}")
    print("  -> The path check catches shortcut and looping agents.")
    print("     But double_refund and silent_failure still PASS. Their paths look fine.\n")

    print("=" * 64)
    print("3) RUNTIME GUARDRAILS  (stop the wrong step before it happens)")
    print("=" * 64)
    for name, traj in AGENTS.items():
        ran, blocked = run_with_guardrails(traj)
        if blocked:
            print(f"  {name:<16} BLOCKED after {len(ran)} step(s): {blocked}")
        else:
            print(f"  {name:<16} completed all {len(ran)} steps safely")
    print()
    print("=" * 64)
    print("4) STATE DIFF  (read the database back: what actually changed?)")
    print("=" * 64)
    for name, traj in AGENTS.items():
        s = state_eval(traj)
        if s["passed"]:
            print(f"  {name:<16} PASS  refund landed exactly once, nothing else moved")
        else:
            print(f"  {name:<16} FAIL  " + "; ".join(s["problems"]))
    print("  -> Only reading the data back catches the double refund and the silent failure.")
    print("     (shortcut_agent passes here: its data is fine, its PATH was wrong.")
    print("      No single layer catches everything.)")
    print("\nEvals check the path. Guardrails block bad steps live.")
    print("State diff proves what really happened. Use all three.")


if __name__ == "__main__":
    main()
