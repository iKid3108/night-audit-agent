"""Night Audit Agent — autonomous 6-hour audit loop.

Design (per coordinator verdict): correctness is deterministic (audit.py +
stdlib tests). The local LLM (Ollama qwen2.5:0.5b, $0) is only a router /
report narrator. Tirion is used sparingly: max 6-8 headless checkpoint
turns per run (hour 0/2/4/6), each stop-lossed at 8 minutes, session IDs
recorded for the demo video. Omega orchestrates the run (see
scripts/run-with-omega.sh) and provides durable session/memory.

Pull-the-plug: state is checkpointed to runs/state.json after every cycle;
on restart the agent resumes from the last completed cycle.
"""
import argparse
import json
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent.audit import audit_tree, score

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "runs"
REPORT_DIR = ROOT / "reports"
STATE = LOG_DIR / "state.json"
OLLAMA = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:0.5b"


def now():
    return datetime.now(timezone.utc).isoformat()


def log_event(run_log, event, **fields):
    record = {"ts": now(), "event": event, **fields}
    with open(run_log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    print(json.dumps(record), flush=True)
    return record


def ollama_next_step(findings):
    """One short router call. Failure is recorded, never fatal."""
    summary = ", ".join(sorted({f["rule"] for f in findings})) or "none"
    prompt = (f"Audit findings rules: {summary}. Reply with exactly one short "
              f"line starting with 'next step:' naming the highest-severity fix.")
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False,
                       "options": {"num_ctx": 1024, "num_predict": 32}}).encode()
    req = urllib.request.Request(OLLAMA, data=body,
                                 headers={"Content-Type": "application/json"})
    started = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read())
        return {"ok": True, "model": MODEL,
                "latency_s": round(time.time() - started, 1),
                "reply": data.get("response", "").strip()[:200]}
    except Exception as exc:  # recorded honestly in the log
        return {"ok": False, "model": MODEL,
                "latency_s": round(time.time() - started, 1),
                "error": str(exc)[:200]}


def run_tests():
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT, capture_output=True, text=True, timeout=300)
    return {"ok": proc.returncode == 0,
            "tail": (proc.stderr or proc.stdout)[-500:]}


def tirion_checkpoint(run_log, label):
    """One headless Tirion turn, 8-minute stop-loss, session ID recorded."""
    prompt = (f"Night Audit Agent checkpoint {label}. Read reports/latest.md "
              f"and reply with one sentence: the single most important audit "
              f"fix remaining. Do not edit files.")
    started = time.time()
    try:
        import os
        env = {**os.environ, "TIRION_BUILD_PROVIDER_PROFILE": "ollama",
               "TIRION_BUILD_BASE_MODEL": MODEL}
        proc = subprocess.run(
            [str(Path.home() / ".local/bin/tirion"), "--prompt", prompt],
            cwd=ROOT, capture_output=True, text=True, timeout=480, env=env)
        out = (proc.stdout + proc.stderr)[-1000:]
        log_event(run_log, "tirion_checkpoint", label=label, ok=proc.returncode == 0,
                  latency_s=round(time.time() - started, 1), output_tail=out)
    except subprocess.TimeoutExpired:
        log_event(run_log, "tirion_checkpoint", label=label, ok=False,
                  latency_s=round(time.time() - started, 1),
                  error="stop-loss: exceeded 8 minutes (known limitation)")


def write_report(cycle, findings, tests, router):
    REPORT_DIR.mkdir(exist_ok=True)
    lines = [f"# Night Audit report — cycle {cycle}", f"Generated: {now()}",
             f"Findings: {len(findings)} (weighted score {score(findings)})",
             f"Tests: {'PASS' if tests['ok'] else 'FAIL'}",
             f"Router ({MODEL}): {router.get('reply') or router.get('error')}", ""]
    for f in findings:
        lines.append(f"- [{f['severity']}] {f['rule']} {f['file']}:{f['line']} — {f['message']}")
    text = "\n".join(lines) + "\n"
    (REPORT_DIR / f"cycle-{cycle:03d}.md").write_text(text)
    (REPORT_DIR / "latest.md").write_text(text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=6.0)
    ap.add_argument("--interval", type=int, default=600, help="seconds between cycles")
    ap.add_argument("--tirion", action="store_true", help="Tirion checkpoint turns")
    ap.add_argument("--once", action="store_true", help="single cycle (smoke test)")
    args = ap.parse_args()

    LOG_DIR.mkdir(exist_ok=True)
    state = {"cycle": 0, "started_at": now()}
    if STATE.exists() and not args.once:
        state = json.loads(STATE.read_text())
        resumed = True
    else:
        resumed = False
    run_log = LOG_DIR / f"run-{state['started_at'][:10]}.jsonl"
    log_event(run_log, "run_resumed" if resumed else "run_started",
              cycle=state["cycle"], hours=args.hours, interval_s=args.interval,
              model=MODEL, cost_usd=0)

    deadline = time.time() + args.hours * 3600
    while True:
        cycle = state["cycle"] + 1
        findings = audit_tree(ROOT / "sample_app", ROOT / "tests")
        tests = run_tests()
        router = ollama_next_step(findings)
        write_report(cycle, findings, tests, router)
        log_event(run_log, "cycle_complete", cycle=cycle,
                  findings=len(findings), score=score(findings),
                  rules=sorted({f["rule"] for f in findings}),
                  tests_ok=tests["ok"], router=router)
        state["cycle"] = cycle
        state["last_cycle_at"] = now()
        STATE.write_text(json.dumps(state, indent=2))
        # Tirion checkpoints at hour 0/2/4/6 only (interval 600s => every 12 cycles)
        if args.tirion and (cycle == 1 or cycle % 12 == 0):
            tirion_checkpoint(run_log, f"cycle-{cycle}")
        if args.once or time.time() + args.interval > deadline:
            break
        time.sleep(args.interval)
    log_event(run_log, "run_finished", cycles=state["cycle"])


if __name__ == "__main__":
    main()
