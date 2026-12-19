# Tirion + Omega feedback (for the submission form)

## Tirion
- Free beta + BYO model worked: Ollama qwen2.5:0.5b auto-discovered as a
  provider, headless `--prompt` turns recorded with session IDs, $0.00.
- Pain: on 1.5 shared CPU cores with a 0.5B model, one turn took ~5m18s
  (8,683 input tokens of agent prompt). A "small model / short prompt"
  mode would help low-end hardware a lot.
- We used Tirion as a checkpoint reviewer (hour 0/2/4/6), not per-iteration.

## Omega
- `omega subagent run` supervising a long command with a durable,
  replayable session record is exactly what a 6-hour unattended run needs.
- Echo model proved plumbing fast; docs were clear that echo ≠ competence.
- Pain: none blocking; timeout flags for multi-hour runs could be
  surfaced more prominently in --help examples.
