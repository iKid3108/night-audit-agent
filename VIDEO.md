# Demo video (2:48, ≤3 min)

**Video:** [`demo.mp4`](demo.mp4) in this repo
(https://github.com/iKid3108/night-audit-agent/blob/main/demo.mp4),
rendered by `scripts/make-video.py` from the real final log
(`runs/run-2026-12-19-alibaba-final.jsonl`). Duration 168s.

Slides, with the interruptions stated honestly:

1. **0:00–0:28 Title.** 6-hour autonomous audit, 36 cycles, $0 —
   "Interrupted for real. Resumed every time."
2. **0:28–0:56 Architecture.** Omega supervises leg 1 (cycles 1–30),
   deterministic audit decides truth, Ollama qwen2.5:0.5b routes and
   never gates, Tirion checkpoints with session IDs logged.
3. **0:56–1:24 Tirion checkpoints (honest).** cycle-1 ok (344s);
   cycle-12 and cycle-24 **failed** (workspace volume changed after
   host restarts). Failures logged verbatim, not hidden.
4. **1:24–1:52 The run.** 36 `cycle_complete` events,
   `run_finished=true`, findings score 23 → 0 after PR #1 merged,
   tests PASS every cycle.
5. **1:52–2:20 Pull-the-plug, for real.** Resumed 6× from
   checkpointed state; migrated Muse VM → Alibaba at cycle 30;
   gap 17:10–18:49 WIB (Ollama thrash + console reboot); cycles
   34–36 finished without the model (router connection-refused,
   deterministic audit + tests still PASS). No Tirion/Omega on the
   Alibaba leg.
6. **2:20–2:48 Results.** PR #1 merged, score 0, 4 tests PASS.
   **Sonar pending `SONAR_TOKEN`** — workflow committed, no scan
   result claimed; local analysis OK
   (`reports/sonar-before-after.md`). Total cost $0.

**YouTube (Unlisted):** https://youtu.be/xbTZzlGGOU4

**SonarQube Cloud:** https://sonarcloud.io/project/overview?id=iKid3108_night-audit-agent

