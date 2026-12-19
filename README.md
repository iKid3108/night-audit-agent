# Night Audit Agent

An autonomous agent that audits a repository for **6 hours without human
intervention** — triaging code-quality/security findings, running tests,
proposing fixes as pull requests, and writing a report every cycle.
Built for the WeMakeDevs **Night Shift** hackathon (solo entry).

## Architecture

```
Omega (orchestration, durable supervised session)
  └─ agent/main.py — 6h loop, cycle every 10 min, state checkpointed
       ├─ agent/audit.py   deterministic checks (the source of truth)
       ├─ unittest         stdlib test run every cycle
       ├─ Ollama qwen2.5:0.5b (local, $0) — router/narrator only
       └─ Tirion (headless) — max 6–8 checkpoint turns at hour 0/2/4/6,
                              8-minute stop-loss, session IDs logged
```

**Design principle:** correctness never depends on the LLM. The model is
small (0.5B, CPU-only) and weak at coding, so deterministic scripts decide
what is true; the model only names the next step and narrates reports.
Tirion turns take ~5 minutes on this hardware, so Tirion is a checkpoint
reviewer, never in the per-iteration path.

## What it audits

`sample_app/` starts intentionally imperfect (an `eval()`, a bare
`except:`, a leftover TODO, an unpinned dependency, a module without
tests). Rules: EVAL001, SEC001, EXC001, SQL001, TODO001, CPLX001, DEP001,
TEST001 — see `agent/audit.py`. Template fixes live in `agent/fixes.py`
and land via a real PR (see repo history), verified by re-audit + tests.

## Run it

```bash
# local model (free)
ollama serve & ollama pull qwen2.5:0.5b

# smoke test: one cycle
python3 agent/main.py --once

# the real 6-hour run, supervised by Omega
scripts/run-with-omega.sh
```

Logs: `logs/run-YYYY-MM-DD.jsonl` (one JSON event per line, UTC
timestamps). Reports: `reports/cycle-NNN.md`, `reports/latest.md`.
**Pull-the-plug:** kill the process mid-run and restart — state in
`logs/state.json` resumes from the last completed cycle.

## SonarQube

`sonar-project.properties` + `docs/sonar-workflow.yml` (copy to `.github/workflows/` once the token has workflow scope) run SonarCloud
analysis on every push/PR (needs `SONAR_TOKEN` repo secret). Before/after
results are recorded in `reports/sonar-before-after.md`.

## Honest limitations

- qwen2.5:0.5b on 1.5 shared CPU cores: router replies are short and
  sometimes generic; they never gate a fix.
- Tirion headless turns: ~5m18s each here; >8 min triggers stop-loss and
  is logged as a known limitation, not hidden.
- Total spend: **$0** (local model, free tiers only).

## Evidence

- `VERIFICATION.md` — Tirion + Omega access verification (real calls)
- `logs/` — the 6-hour run log
- `reports/` — per-cycle audit reports, SonarQube before/after
- `VIDEO.md` — 3-minute demo script; video link added before submit
- `FEEDBACK.md` — Tirion/Omega feedback form answers
