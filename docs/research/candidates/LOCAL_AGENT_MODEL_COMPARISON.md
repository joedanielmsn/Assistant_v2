# Local Agent Model Comparison — HLNA

**Status:** Model evaluation plan; no model selected for final HLNA.  
**Target hardware:** 16 GB system RAM, RTX 3050 Laptop 4 GB VRAM, integrated Radeon GPU.  
**Current baseline:** User's Ollama Qwen3.5-2B Q4 model, previously configured at 16K context.

## Executive conclusion

The best model is not necessarily the one with the highest benchmark score. HLNA needs a model that can converse naturally, use tools reliably, handle personal context locally, fit a 4 GB GPU, and behave predictably in a long-running agent loop.

Keep three candidates in the focused comparison:

1. **Qwen3.5-2B Q4** — general-purpose baseline and current known setup. Strongest starting point for ordinary local chat and private-context workflows, but Agent Mode needs 32K in Row-Bot and the 4 GB GPU headroom is uncertain.
2. **Toolcall-2B Q4** — a tool-use fine-tune of Qwen3.5-2B. Same broad parameter/weight class, with improved BFCL function-calling scores in its author's harness. It is a plausible alternative when tool execution reliability matters more than the base model's general behavior. It has a weaker refusal/irrelevance score, so HLNA's deterministic broker must be authoritative.
3. **BotPsy-0.8B Q4/Q8** — much smaller purpose-trained agent model. Attractive for generic, low-risk, non-sensitive tasks, but its own model card excludes personal and sensitive information. It cannot be HLNA's general personal assistant model.

Do not run multiple models concurrently on the reference laptop. Use one inference supervisor and test model switching before adopting a multi-model routing design.

## Candidate comparison

| Model | GGUF Q4 | GGUF Q8 | Context / mode | Best role | Main caveat |
|---|---:|---:|---|---|---|
| Qwen3.5-2B | ~1.3 GB | ~2.0 GB | 262K native; default non-thinking | General local assistant baseline | 32K Agent Mode may be tight on 4 GB VRAM |
| Toolcall-2B | ~1.22 GB | ~1.93 GB | Example uses 8K; thinking off by default | General tool-routing alternative | One author's BFCL harness; weaker refusal/irrelevance |
| BotPsy-0.8B | ~0.53 GB | ~0.81 GB | Example uses 32K; thinking must be on | Generic low-risk non-sensitive tool routing | Explicitly not intended for personal/sensitive information; weak deep research |

File sizes are model weights only, not full runtime memory. KV cache, runtime buffers, desktop GPU use and other applications add to total memory.

## Evidence and caveats

### Qwen3.5-2B

- Official Qwen model card reports 262,144 native context, tool-use support and default non-thinking mode for the 2B model.
- Official agent benchmark rows (BFCL-V4 43.6 and TAU2-Bench 48.8) are reported in the model card's Thinking section. They should not be treated as expected results from the default non-thinking configuration.
- Row-Bot recognizes the Qwen3.5 family as tool-capable and performs an Ollama tool round-trip readiness probe.
- Row-Bot's Agent Mode requires at least 32,000 tokens; Chat Only requires 16,384. Its compact prompt profile at 32K and below reduces the prompt envelope but does not change the separate readiness gate.
- The Q4_K_M 32K memory estimates found in third-party calculators vary materially. Measure actual VRAM/RAM on the target machine rather than trusting one estimate.

### Toolcall-2B

- Apache-2.0 model fine-tuned from Qwen3.5-2B for local tool routing.
- Its author reports BFCL v4 overall 36.35 versus 33.85 for the base, with mean over 20 categories 59.05 versus 48.13 and multi-turn 22.12 versus 17.75.
- These results were measured with vLLM, BF16 and one author's reproducible harness, not the official leaderboard. The quantized GGUF builds have not been separately benchmarked.
- The model card explicitly reports a weaker refusal/irrelevance score than the base: 72.5 versus 77.9. This is a significant agent-safety caveat. HLNA must not trust its abstention behavior; unknown or unsupported actions are blocked by the host broker regardless of what the model says.
- Q4_K_M GGUF is about 1.22 GB; Q8_0 is about 1.93 GB. It uses Qwen3.5's native XML tool-call format and has thinking off by default.
- The GGUF author reports one CPU test at roughly 33 tokens/sec on an ARM CPU. This is not a performance prediction for the user's Ryzen/RTX laptop.

### BotPsy-0.8B

- Apache-2.0 model based on Qwen3.5-0.8B, specifically post-trained for function calling and agent workflows.
- Q4_K_M GGUF is about 0.53 GB; Q8_0 about 0.81 GB.
- Publisher reports strong small-model results. The Q4 GGUF averages about 1.5 points below BF16 across its ten reported benchmark rows.
- All reported comparisons use thinking mode. The model must run with thinking enabled; the chat template defaults to non-thinking.
- The GGUF evaluation used llama.cpp on H100 GPUs. No 4 GB laptop benchmark is established.
- Model card says it is best for low-to-medium difficulty, primarily English, and not intended for personal information or other sensitive applications. Keep it out of private memory, personal files, email, messages, calendar details, finance and health workflows.
- Deep research/open-ended retrieval remains weak.

## Integration feasibility with Row-Bot

- Qwen3.5-2B is already supported through Row-Bot's Ollama provider path.
- Toolcall-2B uses Qwen3.5's native XML tool-call format and is offered as both Ollama and llama.cpp GGUF. It may be tested through Ollama first; require Row-Bot's actual tool-call readiness probe.
- BotPsy's direct route is a local llama.cpp OpenAI-compatible endpoint, with Qwen3.5 Jinja template and thinking enabled. Row-Bot supports a local custom llama.cpp endpoint, structured tool-call probe and tool-result round-trip probe. Set the endpoint's reasoning mode to On explicitly.
- All custom endpoints must bind to loopback, authenticate, and be managed by HLNA. A successful model probe does not prove safe execution or task quality.

## Recommended evaluation order

1. Keep the current Qwen3.5-2B Q4 as the control.
2. Test Toolcall-2B Q4 with the same context, tool schemas, prompts and tasks. Focus especially on invalid requests, unsupported tools, missing arguments and refusal/abstention because its published refusal score regresses.
3. Test BotPsy Q4 and Q8 only with synthetic/non-sensitive prompts. Compare task quality, model latency, memory and reasoning token count.
4. Use the same local inference engine and hardware for all tests. Do not compare benchmark scores from different engines as if they were directly interchangeable.
5. Test 32K Agent Mode with actual Row-Bot prompts and the user's 4 GB GPU. Measure first-token latency, tokens/sec, peak VRAM, system RAM, tool-call errors, complete task success and responsiveness.
6. If 32K local agent use is too heavy, do not silently reduce context below Row-Bot's 32K readiness requirement. Keep local Chat Only at 16K and consider a separate low-memory agent only if it passes its own 32K tool-flow tests; otherwise use an explicitly selected stronger/cloud route for complex work.

## HLNA policy

- One model loaded at a time on Low Power.
- No specialist model may change permissions, authorize tools or bypass the universal capability broker.
- Toolcall-2B's weaker refusal behavior is contained by default-deny policy and exact-action approvals.
- BotPsy receives no private or sensitive context.
- Model routing is deterministic and inspectable. Do not add a second model merely because it scores higher on one benchmark.
- A model swap may occur only between tasks, never in the middle of a user-directed operation.
- Foreground interaction and gaming take priority over inference and background learning.

## Sources

- Qwen3.5-2B: https://huggingface.co/Qwen/Qwen3.5-2B
- Toolcall-2B: https://huggingface.co/ajvikram/toolcall-2b
- Toolcall-2B GGUF: https://huggingface.co/ajvikram/toolcall-2b-gguf
- BotPsy model and GGUF: https://huggingface.co/qvac/BotPsy-0.8B and https://huggingface.co/qvac/BotPsy-0.8B-GGUFs
- BotPsy technical article: https://huggingface.co/blog/qvac/botpsy
- Hugging Face editorial review: https://huggingface.blog/blog/qvac-botpsy/
