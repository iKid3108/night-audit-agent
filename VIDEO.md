# Demo video (≤3 min) — script

1. **0:00–0:30 Problem + architecture.** Night Audit Agent: 6 hours,
   no human. Diagram from README: Omega supervises, deterministic audit
   decides truth, Ollama 0.5B routes, Tirion checkpoints.
2. **0:30–1:15 Tirion building/reviewing.** Show a Tirion headless
   checkpoint turn + session ID in `logs/run-*.jsonl`
   (`tirion_checkpoint` events), and the verification sessions in
   VERIFICATION.md.
3. **1:15–2:00 The 6-hour run.** Scroll the JSONL log: cycle_complete
   events every 10 min, findings score dropping after the fix PR merged,
   tests PASS. Show `reports/latest.md`.
4. **2:00–2:30 Pull-the-plug.** Kill the agent mid-cycle, restart it,
   show `run_resumed` and cycle count continuing from `logs/state.json`.
5. **2:30–3:00 Results.** Merged PR, SonarCloud before/after
   (reports/sonar-before-after.md), $0 total cost, honest limitations.

Video link: _added before submit (freeze 22 Dec 23:59 WIB)_
