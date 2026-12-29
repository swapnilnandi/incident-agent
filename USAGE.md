# Usage declaration

## Deterministic run (committed `outputs/` and `traces/`)
- Models: none. Tokens: 0.
- Read tool calls in the sample run (12 incidents): 228
- Libraries: Python standard library only. Randomness: none in the agent. Stress-test seeds are given on the command line (for example 1000, 5000, 9000, 20000).
- Configuration: knowledge.json, playbooks.json.

## Real-model runs (`outputs_llm/`, `traces_llm/`, and the `llm_run_*.log` files)
- Model: gemini-3.5-flash-lite, called through Google AI Studio's OpenAI-compatible endpoint (generativelanguage.googleapis.com), free tier.
- External services: Google Gemini API only. No other service, no hosted database, no cloud account of ours is touched; the investigated platform is a local simulator.
- Settings: temperature 0, reasoning_effort low, JSON output mode, 3 seconds pause between calls, 180 second timeout, up to 6 retries on rate limits. No random seed is available on this endpoint, so answers can differ a little between runs.
- Prompt: the SYSTEM text in llm.py. Model answers must cite record IDs that tools returned; a rejected answer is sent back with the reason (up to 2 corrections).
- Final full run (`llm_run_3_final.log`): 12 incidents, 53,830 tokens, 88 read-only tool calls by the model (316 read calls including the rules engine), 12 of 12 correct, 11 agreements with the rules engine and 1 disagreement.
- Earlier full runs: `llm_run_1_model_alone.log` 52,353 tokens (model alone 10 of 12); a first full run with an older, stricter checker used 23,077 tokens (log not kept); `llm_run_2.log` 54,474 tokens (11 of 12). Single-incident tests used 3,029 and 6,192 tokens.
- Total recorded tokens across all real-model runs: about 193,000.

## Development assistance
Code and documents were written with Claude (Anthropic, Claude Sonnet 5.5) during the hackathon.
