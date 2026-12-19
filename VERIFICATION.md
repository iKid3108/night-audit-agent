# Night Shift verification (19 Dec 2026, free only, $0 spent)
- Omega: npx @future-agi/omega 1.5.0; 1 real echo call completed, runId run_3be6a6ca-420f-4f0a-a0c7-557ea6a93122, session 48be7639-1074-4fc2-88c0-d92ac2d95e2d. Echo proves plumbing, not model competence. Real model for 6h run still needs free local Ollama or provider key.
- Tirion: CLI 0.5.0.983 installed free (beta, BYO model). Provider ollama discovered qwen2.5:0.5b local. Ollama 0.40.24 + qwen2.5:0.5b (397MB) pulled free; direct API generate OK in 5s at num_ctx 1024.
- Tirion headless call via Ollama: session sess_1cbfad4fe8d91e4b created, first attempt timed out at 110s (CPU, large agent prompt). Longer retry running.
- Scope locked: Night Audit Agent.
- Risks: CPU-only 1.5 shared cores, memory tight; 0.5b model weak for coding; 6h run must be mostly deterministic audit steps with small model calls, or need stronger free model/provider approval. SonarQube Cloud + video still pending.
- Tirion retry: session sess_203bba6c03b2d70e, 8,683 input + 64 output tokens, $0.00, stopped at my 64-token cap. Real model call proven; success retry without cap running. Latency ~5m18s per Tirion turn on CPU 0.5b — build turns will be slow; plan deterministic code + few Tirion turns, record session IDs for video/feedback.
- Tirion success retry stopped after >8m (model generating long on CPU). Verdict: access VERIFIED free for both tools, but Tirion turn latency ~5m+ and 0.5b quality are the main risks. GO only with small deterministic scope + few Tirion turns recorded; otherwise stop-loss.
