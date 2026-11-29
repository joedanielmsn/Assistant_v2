# BotPsy-0.8B: Small Local Agent Model Audit

**Status:** Conditional model candidate only; not a desktop foundation and not approved as HLNA's general personal-data agent.  
**Inspected:** 30 November 2026.  
**Purpose:** Determine whether a purpose-trained sub-billion model can provide useful local tool use with much lower model memory than the current Qwen3.5-2B baseline.

## Executive finding

BotPsy is worth adding to HLNA's model evaluation set. It is a 0.8B Qwen3.5-derived model specifically post-trained for function calling and agent workflows. Its Q4_K_M GGUF is about 0.53 GB and Q8_0 about 0.81 GB. The published results are unusually strong for its size: Q4_K_M remains close to the BF16 source on tool benchmarks, with roughly 1.5 points average loss across ten reported benchmarks. The GGUF repository provides a working 32K context example using llama.cpp.

It is **not** a general replacement for Qwen3.5-2B or a frontier model. The authors position it for low-to-medium difficulty and English-first use. Deep research and open-ended retrieval remain weak. It is explicitly not intended for applications involving money, personal information, health or other sensitive topics. Therefore HLNA must not make it the default model for private memory, personal files, email/messages, finance, health or other sensitive personal workflows.

**Recommendation:** test BotPsy as a narrowly scoped, low-risk tool-use specialist. Keep the general local model as the default assistant. Only route generic, non-sensitive tasks to BotPsy after replay and simulated-environment testing. Do not rely on it for security decisions, approvals or authorization.

## Source and licensing

- Original model: https://huggingface.co/qvac/BotPsy-0.8B
- GGUF model: https://huggingface.co/qvac/BotPsy-0.8B-GGUFs
- Original technical article: https://huggingface.co/blog/qvac/botpsy
- Independent Hugging Face editorial assessment: https://huggingface.blog/blog/qvac-botpsy/
- License stated by the publisher: Apache-2.0. The model is based on Qwen3.5-0.8B, also Apache-2.0.
- Training code and training datasets are not included as a complete reusable training package; the model weights and attribution/license files are published.

The GGUF repository publishes:
- BF16: about 1.52 GB
- Q8_0: about 0.81 GB
- Q4_K_M with importance-matrix calibration: about 0.53 GB

The publisher recommends Q8_0 when memory permits. Q4_K_M is the tight-memory option and remains close on tool-use benchmarks.

## Capability evidence

The publisher reports these scores for BotPsy versus Qwen3.5-0.8B-Think and Qwen3.5-2B-Think:

| Benchmark | BotPsy-0.8B | Qwen3.5-0.8B-Think | Qwen3.5-2B-Think |
|---|---:|---:|---:|
| BFCL v4 | 44.0 | 23.4 | 37.7 |
| ACEBench | 58.7 | 30.1 | 55.4 |
| tau-bench | 51.5 | 23.2 | 46.5 |
| Claw-Eval | 46.5 | 39.3 | 48.9 |
| BrowseComp-Plus | 4.5 | 1.9 | 2.8 |
| ToolSandbox | 64.6 | 30.5 | 41.2 |

The same article reports:
- 75 average score on simple single-tool-call scenarios.
- 39.5 on complex scenarios, compared with 17.9 for its base and 30.8 for Qwen3.5-2B-Think.
- Complex information retrieval/research remains weak (15).
- Instruction following is strong for its size, but performance drops over accumulated multi-turn instructions.
- It is more efficient than its base model in reasoning tokens and has fewer repetitive reasoning loops.

### Important benchmark caveats

- All reported comparisons were run in thinking mode.
- The source-model benchmark used vLLM; the GGUF comparison used llama.cpp on NVIDIA H100 hardware, not a 4 GB laptop GPU.
- Q4_K_M averages about 1.5 points below the BF16 GGUF across the ten reported benchmark rows, but this does not guarantee the same behavior on HLNA's prompts or tools.
- Benchmarks show relative performance under the publisher's harness, not production reliability.
- Hugging Face's editorial review recommends replaying representative prompts and then testing simulated tools, missing parameters, timeouts, malicious tool output and complete multi-step trajectories before any live actions.

## Integration path

The most direct Row-Bot-compatible path appears to be a local llama.cpp OpenAI-compatible endpoint:

1. Run llama-server with the BotPsy GGUF, the Qwen3.5 chat template enabled (--jinja), a fixed 32K context and chat_template_kwargs.enable_thinking=true.
2. Register it in Row-Bot as a local custom OpenAI-compatible endpoint with the llama_cpp profile.
3. Configure the endpoint's reasoning mode to On because BotPsy was trained and evaluated in thinking mode; the generic Qwen3.5-2B non-thinking default must not be copied to BotPsy.
4. Run Row-Bot's custom endpoint readiness probe. Require structured tool calling and a full tool-result round trip; do not trust a model-family label alone.
5. Check streamed tool calling. If the endpoint only passes non-streaming probes, keep the documented non-stream fallback or reject it if the latency is unacceptable.
6. Keep the endpoint loopback-only and authenticated by HLNA. It is a model service, not a security boundary.

Row-Bot's current custom endpoint code supports the llama_cpp profile, extra OpenAI-compatible request fields, chat_template_kwargs.enable_thinking, and a structured tool-call/readiness probe. BotPsy's model ID may not match Row-Bot's built-in Qwen reasoning-family regex, so the endpoint must explicitly set reasoning_mode: on; test that the generated request really contains the required chat_template_kwargs.

Do not run a second persistent inference server. HLNA should own one local inference supervisor and ensure only one model is loaded at a time. If BotPsy and Qwen3.5-2B are both retained, swap models on demand and measure load/swap latency. A model switch must never interrupt a running user task.

## Safe intended role in HLNA

Potentially suitable after validation:
- Generic, non-sensitive function selection and schema filling.
- Basic calculator, generic public-web search and simple app navigation.
- Simple local demo tasks using synthetic data.
- Read-only tasks whose prompts contain no private user information.

Do not route to BotPsy:
- Private memory, personal documents, messages, email, calendar details or identity information.
- Money, purchases, payments, banking, health, safety-critical or other sensitive actions.
- Approval decisions, permission changes, security policy, or trust decisions.
- Unbounded deep research or complex code generation.
- Any task where a mistake could have serious consequences.

The application—not BotPsy—must validate schemas, arguments, user identity, permissions, target, side effects and approval requirements. A model's refusal or tool-selection score is never authorization.

## Focused proof-of-fit

Run a small, reproducible evaluation before adding it to the default model list:

1. **Replay:** at least 50 representative synthetic, non-sensitive prompts: correct tool, wrong tool, no tool needed, missing argument, ambiguous request, invalid argument, and prompt injection in tool output.
2. **Simulation:** run complete tool trajectories against fake tools with timeouts, empty results, duplicate results, stale IDs and reordered responses. Enforce strict step/token/time limits.
3. **Local model:** compare Q4_K_M and Q8_0 on the same machine and 32K context. Record first-token latency, total latency, tokens/sec, peak VRAM/RAM, tool-call validity and end-to-end completion.
4. **Row-Bot integration:** confirm custom endpoint probe, tool round trip, reasoning mode On, streaming behavior and tool history survive at least five tool turns.
5. **Resource switching:** verify only one model is resident, model swap is cancellable and safe, and the old model releases VRAM.
6. **Privacy boundary:** verify the router never sends private memory, personal files, messages or credentials to BotPsy.

Do not promote it to live write access based on aggregate benchmark scores. Promote individual low-risk tool classes only after their own tests pass.

## Decision

BotPsy is a strong low-memory specialist model candidate, not the primary HLNA assistant model. Its Q4/Q8 sizes make it attractive for the 4 GB GPU, but its thinking requirement, English-first limitation, research weakness, personal-data restriction and H100-only published GGUF tests require careful validation. Keep it in the evaluation set; do not select it as a foundation or allow it to handle sensitive personal workflows.
