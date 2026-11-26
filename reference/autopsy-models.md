---
title: "Autopsy model tiers — capabilities, aliases, fallbacks"
description: "How artwork-autopsy routes each kind of model call to a configurable tier: the capabilities, the AUTOPSY_LLM__ALIAS_* keys that map them, the per-tier fallback chains, and the synthesis panel."
---

Autopsy never names a model in code. A step asks for a **capability** (what kind of thinking it
needs), the capability routes to a **tier**, and each tier is an **alias** you configure. The alias is
passed unchanged to your endpoint, which can be any **OpenAI-compatible** server: a LiteLLM gateway, a
provider's own API, or a local server. A model swap is one config line; moving a capability to another
tier is one edit in `src/autopsy/ai/tiers.py`, the only place that mapping lives.

For where the key and endpoint come from (hosted group key vs. self-host), see
[Bring your own AI](/guides/bring-your-own-ai/).

## Capabilities and tiers

| Capability | Tier | Config key | Default alias | Used for |
|---|---|---|---|---|
| `classify` | `fast` | `AUTOPSY_LLM__ALIAS_FAST` | `analysis/fast` | Quick-pass per-member labelling, the advisory URL hints, artist-note translation, and the default of the standalone `judge()` primitive. High volume, cheap. |
| `navigate` | `fast` | `AUTOPSY_LLM__ALIAS_FAST` | `analysis/fast` | Run-graph navigation: many small graph-query tool calls. Wants a model that is reliable at tool calls, not a reasoning model. |
| `investigate` | `agent` | `AUTOPSY_LLM__ALIAS_AGENT` | `analysis/agent` | The analyst session (the long tool loop over the evidence), plus the tool-using sub-tasks: the wayback specialist, the run-graph cartographer, the subtree scope judge, and the re-read loop of the evaluation pass. Wants a strong tool-calling model. |
| `finalize` | `finalize` | `AUTOPSY_LLM__ALIAS_FINALIZE` | `analysis/finalize` | One-shot work over gathered evidence, no tools: the verdict synthesis, the orientation judge, and the grade of the evaluation pass. Wants a big reasoning model. |
| `reflect` | `think` | `AUTOPSY_LLM__ALIAS_THINK` | `analysis/think` | The conservator-facing narration (`understand.md`); also the orientation judge's fallback after the same permanent error twice. |
| `vision` | `vision` | `AUTOPSY_LLM__ALIAS_VISION` | `analysis/vision` | Rendered output and on-screen text. The tier is defined; no pipeline step calls it on `main` yet. |
| `code` | `code` | `AUTOPSY_LLM__ALIAS_CODE` | `analysis/code` | Decompiled-code and binary-structure reasoning. The tier is defined; no pipeline step calls it on `main` yet. |

`investigate` and `finalize` are split on purpose: exploring the evidence is a tool loop, writing the
verdict is one focused shot without tools, and the two are usually best served by different models.
Each is dialled independently.

The default aliases are LiteLLM-style names. Against a plain provider endpoint, set each key you use
to a model name that endpoint accepts; unset tiers keep their default alias, so set at least `fast`,
`agent`, `finalize` and `think` for a full run.

```bash
AUTOPSY_LLM__BASE_URL=http://localhost:11434/v1   # any OpenAI-compatible endpoint
AUTOPSY_LLM__API_KEY=sk-…
AUTOPSY_LLM__ALIAS_FAST=<small model>
AUTOPSY_LLM__ALIAS_AGENT=<tool-calling model>
AUTOPSY_LLM__ALIAS_FINALIZE=<reasoning model>
AUTOPSY_LLM__ALIAS_THINK=<reasoning model>
```

## Fallbacks

Each tier has a fallback chain: `AUTOPSY_LLM__ALIAS_<TIER>_FALLBACKS` (`…_FAST_FALLBACKS`,
`…_THINK_FALLBACKS`, `…_VISION_FALLBACKS`, `…_CODE_FALLBACKS`, `…_AGENT_FALLBACKS`,
`…_FINALIZE_FALLBACKS`). The value is a comma-separated list of aliases, tried in order. Empty (the
default) means no fallback.

- A fallback is used only when the tier's alias keeps failing **transiently**: a gateway 5xx or 429
  after the client's own retries, or a 400 whose body is a provider-side internal error, overload or
  timeout. Transient 400s are still retried in place when no fallback is set.
- **Permanent** rejections (schema, tool, authentication, context length) never fall back.
- `classify` additionally asks the first `fast` fallback once when the model's output keeps failing
  validation, before that member is given up.
- The chain belongs to the capability's tier: `fallbacks_for(capability)` resolves capability → tier
  → `alias_<tier>_fallbacks`.

## Synthesis panel

`AUTOPSY_LLM__ALIAS_SYNTHESIS_PANEL` is a comma-separated list of aliases, one per
contradiction-hunting synthesis pass. Empty (the default) runs the `finalize` alias. The panel is a
list of aliases rather than a pass count because different model families find different
contradictions in the same evidence. A panel member that fails falls back to the `finalize` chain,
minus itself and the other panel members.

## Related knobs

| Key | Default | Meaning |
|---|---|---|
| `AUTOPSY_LLM__MAX_RETRIES` | `8` | Client retries on 429 / 5xx with exponential backoff, honouring `Retry-After`. |
| `AUTOPSY_LLM__REQUEST_TIMEOUT_S` | `120` | Per-attempt HTTP timeout, seconds. |
| `AUTOPSY_LLM__PROMPT_BUDGET_TOKENS` | `100000` | Input budget for single-shot prompts built from a whole record (the narration, the analyst's history). Must fit the smallest context window among a tier's alias and its fallbacks, output included. |
| `AUTOPSY_LLM__EVAL_WORKERS` | `4` | Characterisations the evaluation pass grades in parallel; `1` is sequential. |

## See also

- [Bring your own AI](/guides/bring-your-own-ai/) — whose key, which endpoint.
- [AI configuration](/operations/ai-configuration/) — operator setup of the endpoint and gateway.
- [Autopsy modules](/reference/autopsy-modules/) — where `tiers` sits in the `ai/` layer.
