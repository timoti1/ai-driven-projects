# Compaction resilience extension

`extensions/compaction-resilience.ts` is a pi extension that makes automatic
session compaction (autocompact) robust — and, with the shipped default config,
**pins it to the model you are already talking to**, so it never spins up a
second local model on another GPU and never silently leaks the summary request
to a cloud provider.

## What it does

Hooks `session_before_compact`. Instead of letting compaction fail when the
active model chokes (server restart, timeout, context overflow), it runs a
bounded sequence of summarization attempts:

1. try the **current model** first (`useCurrentModelFirst`),
2. then other discovered models matching `lightPatterns` / `prefer` / `exclude`,
   bounded by `maxAttempts` and `maxAttemptsPerProvider`, each capped by
   `attemptTimeoutMs`, with input trimmed to a token budget (`inputOverheadTokens`,
   `minInputBudgetTokens`, deep-cut fractions on overflow),
3. finally fall back to a deterministic checkpoint summary so compaction never
   hard-fails.

Every attempt is logged to `logFile` (`~/.pi/agent/compaction-resilience.log`).

## Why the shipped config pins to one model

Observed incident (2026-12-09): during autocompact on a 192k-token session, the
local model failed twice while its server was being restarted for unrelated GPU
testing. The default fallback chain then loaded a *different* 27B model onto the
*second* GPU, and ultimately completed the summary through an OpenRouter cloud
model — unwanted cross-GPU activity and an unintended cloud round-trip.

The shipped `extensions/compaction-fallbacks.json` therefore uses:

| Key | Value | Effect |
|---|---|---|
| `maxAttempts` | `1` | exactly one attempt, always the current model (with `useCurrentModelFirst: true`) — no other GPU/model, no cloud fallback. If it fails, compaction retries at the next threshold or via manual `/compact`. |
| `maxOutputTokens` | `32768` | summary output cap (was 8192 — too tight for long sessions on big-context local models). |
| `attemptTimeoutMs` | `600000` | 10 min per attempt; prefilling a ~190k-token context on one local card takes longer than the old 4-min cap. |

## Install

```bash
cp extensions/compaction-resilience.ts ~/.pi/agent/extensions/
cp extensions/compaction-fallbacks.json ~/.pi/agent/compaction-fallbacks.json
# restart pi (or /reload extensions if your build supports it)
```

To let compaction fall back to other models again (e.g. you accept cloud or
multi-GPU usage), raise `maxAttempts` (default 6) in the config file — but see
the incident above first.

## Dependencies

- pi with extension API support (`session_before_compact` event), tested on
  pi 1.8.0; imports `uuidv7` from `@earendil-works/pi-ai` and
  `convertToLlm` / `serializeConversation` from `@earendil-works/pi-coding-agent`.
- No runtime dependencies beyond those two packages (already shipped with pi).

## Verify

Watch the log while compacting:

```bash
tail -f ~/.pi/agent/compaction-resilience.log
# expected with maxAttempts=1: ok reason=threshold model=<your current model> attempts=1 ...
```
