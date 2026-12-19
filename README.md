# Night Audit Agent

An autonomous agent that audits a repository over a **6-hour run
(36 cycles, one every 10 minutes)** — triaging code-quality/security
findings, running tests, proposing fixes as pull requests, and writing
a report every cycle. Built for the WeMakeDevs **Night Shift**
hackathon (solo entry).

> **Honest run history (19 Dec 2026):** the run was *not* 6 hours
> uninterrupted. It survived repeated pull-the-plug events by resuming
> from checkpointed state — see "What actually happened" below. Total
> active cycles: 36/36, final findings score 0, tests PASS every cycle,
> total spend **$0**.

## Architecture

```
Omega (orchestration, durable supervised session)
  └─ agent/main.py — 6h loop, cycle every 10 min, state checkpointed
       ├─ agent/audit.py   deterministic checks (the source of truth)
       ├─ unittest         stdlib test run every cycle
       ├─ Ollama qwen2.5:0.5b (local, $0) — router/narrator only
       └─ Tirion (headless) — checkpoint turns, 8-minute stop-loss,
                              session IDs logged
```

**Design principle:** correctness never depends on the LLM. The model is
small (0.5B, CPU-only) and weak at coding, so deterministic scripts decide
what is true; the model only names the next step and narrates reports.
Tirion turns take ~5 minutes on this hardware, so Tirion is a checkpoint
reviewer, never in the per-iteration path. That design is also why the
run could finish its last cycles with the model offline (see below).

## What actually happened (pull-the-plug, for real)

All timestamps WIB (UTC+7); the JSONL logs use UTC.

- **Cycles 1–30 — Muse VM, Omega-supervised.** Started 08:18 WIB.
  The host runtime restarted repeatedly; the agent resumed from
  `runs/state.json` after cycles 4, 5, 16 and 28 (`run_resumed`
  events in the log). Tirion checkpoint cycle-1 succeeded
  (session `sess_a2e72c04434eb645`, 5m37s, $0). Tirion checkpoints at
  **cycle 12 and cycle 24 failed** — the workspace volume changed
  under Tirion's record after a host restart; the failures are logged
  verbatim (`tirion_checkpoint`, `ok=false`), not hidden.
- **Migration at cycle 30.** The run was deliberately stopped at
  cycle 30 (15:40 WIB) and the repo + log + state were moved to a
  small Alibaba Cloud VM (2 vCPU / 1 GiB). It resumed at cycle 31
  from the same state — no restart from zero.
- **Cycles 31–32 — Alibaba, Ollama local.** Cycle 31 router OK
  (2.9s); cycle 32 router timed out (180.6s, model reload on 882 MB
  RAM). Restarting Ollama with a longer keep-alive then thrashed the
  small VM; SSH was unreachable and the instance was rebooted from
  the cloud console. **Gap: 17:10–18:49 WIB** (no cycles ran).
- **Cycles 33–36 — Alibaba, deterministic finish.** Ollama was
  stopped/disabled to protect the box. Cycle 33's router answered
  once (8.2s); cycles 34–36 log router `Connection refused`
  honestly, while the deterministic audit + unittests kept passing.
  **No Tirion and no Omega on the Alibaba leg.** `run_finished`
  (36 cycles) at 19:19:48 WIB.

So: 36 cycles × 10 min of active auditing across two machines, with
real interruptions, resumed every time from checkpointed state. That
resilience — not an uninterrupted night — is the claim, and the logs
below are the evidence.

## What it audits

`sample_app/` starts intentionally imperfect (an `eval()`, a bare
`except:`, a leftover TODO, an unpinned dependency, a module without
tests). Rules: EVAL001, SEC001, EXC001, SQL001, TODO001, CPLX001, DEP001,
TEST001 — see `agent/audit.py`. Template fixes live in `agent/fixes.py`
and land via a real PR (see repo history), verified by re-audit + tests.
Findings score went **23 → 0** after PR #1 merged; 4 unittests PASS.

## Run it

```bash
# local model (free)
ollama serve & ollama pull qwen2.5:0.5b

# smoke test: one cycle
python3 agent/main.py --once

# the real 6-hour run, supervised by Omega
scripts/run-with-omega.sh
```

Run logs: `runs/run-YYYY-MM-DD.jsonl` (one JSON event per line, UTC
timestamps). Reports: `reports/cycle-NNN.md`.
**Pull-the-plug:** kill the process mid-run and restart — state in
`runs/state.json` resumes from the last completed cycle. This was
exercised for real, repeatedly, during the run above.

## SonarQube

SonarQube Cloud is active via **Automatic Analysis** (GitHub App, org
`ikid3108`); `.github/workflows/ci.yml` only runs the unittests and
`sonar-project.properties` remains committed. Project:
https://sonarcloud.io/project/overview?id=iKid3108_night-audit-agent
— **Quality Gate Passed, 0 open issues, ratings A/A/A** (Security /
Reliability / Maintainability, per the Sonar dashboard on 20 Dec 2026).
Local analysis also OK: deterministic audit 23 → 0 and unittests PASS,
recorded in `reports/sonar-before-after.md`.

## Honest limitations

- qwen2.5:0.5b on shared CPU: router replies are short and sometimes
  generic; they never gate a fix. On a 1 GiB VM the model can thrash
  the box — the final cycles ran without it by design.
- Tirion: 1 of 3 checkpoints succeeded; cycle 12/24 failed on a
  workspace-volume mismatch after host restarts (logged verbatim).
- Omega supervised only the first leg (cycles 1–30); the Alibaba leg
  ran under systemd without Tirion/Omega.
- Total spend: **$0** (local model, free tiers only).

## Evidence

- `runs/run-2026-12-19-alibaba-final.jsonl` — full final log,
  36 `cycle_complete` + `run_finished`
- `runs/run-2026-12-19.jsonl` — first leg (cycles 1–30, Muse VM)
- `runs/state-alibaba-final.json`, `runs/alibaba-resume.log`
- `reports/cycle-001.md` … `reports/cycle-036.md`,
  `reports/latest-alibaba.md`, `reports/sonar-before-after.md`
- `VERIFICATION.md` — Tirion + Omega access verification (real calls)
- `VIDEO.md` — demo video (≤3 min) + link
- `FEEDBACK.md` — Tirion/Omega feedback form answers

## Demo & SonarQube Cloud (update 20 Dec 2026)

- Demo video (YouTube, Unlisted): https://youtu.be/xbTZzlGGOU4
- SonarQube Cloud (Automatic Analysis via the GitHub App, org `ikid3108`): https://sonarcloud.io/project/overview?id=iKid3108_night-audit-agent

No CI token is needed: analysis runs automatically on push.
