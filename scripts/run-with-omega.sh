#!/usr/bin/env bash
# Omega supervises the 6-hour Night Audit run: durable session record in
# .omega/subagent-sessions.json, bounded stdout/stderr evidence, replayable
# with `omega subagent replay <sessionId>`.
set -euo pipefail
cd "$(dirname "$0")/.."
exec npx -y @future-agi/omega subagent run \
  --command python3 \
  --arg agent/main.py --arg --hours --arg 6 --arg --interval --arg 600 --arg --tirion \
  --task "Run the Night Audit Agent for 6 hours: deterministic audit + tests every 10 minutes, Ollama qwen2.5:0.5b router, Tirion checkpoint turns at hour 0/2/4/6. No human intervention." \
  --cwd . \
  --inherit-env \
  --timeout-ms 23400000 \
  --json
