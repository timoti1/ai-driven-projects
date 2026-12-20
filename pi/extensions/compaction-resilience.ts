/** Compaction resilience: bounded summarization input, discovered model fallback chain, mechanical last resort. */
/** session_before_compact -> budgeted LLM attempts on discovered models -> deterministic checkpoint, so compaction never hard-fails. */

import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import { fileURLToPath } from "node:url";
import { uuidv7 } from "@earendil-works/pi-ai";
import type {
  ExtensionAPI,
  ExtensionContext,
  SessionBeforeCompactEvent,
  SessionBeforeCompactResult,
} from "@earendil-works/pi-coding-agent";
import { convertToLlm, serializeConversation } from "@earendil-works/pi-coding-agent";

type AnyModel = {
  id: string;
  provider: string;
  name?: string;
  type?: string;
  baseUrl?: string;
  contextWindow: number;
  maxTokens: number;
  reasoning?: boolean;
  input?: string[];
  cost?: { input?: number; output?: number };
};

type Config = {
  prefer: string[];
  exclude: string[];
  providers: string[];
  lightPatterns: string[];
  useCurrentModelFirst: boolean;
  preferNonReasoning: boolean;
  minContextWindow: number;
  minMaxTokens: number;
  maxAttempts: number;
  maxAttemptsPerProvider: number;
  attemptTimeoutMs: number;
  maxOutputTokens: number;
  inputOverheadTokens: number;
  minInputBudgetTokens: number;
  deepCutTriggerFraction: number;
  deepCutKeepFraction: number;
  overflowPatterns: string[];
  swapListUrl: string;
  logFile: string | undefined;
};

const DEFAULTS: Config = {
  prefer: [],
  exclude: [],
  providers: [],
  lightPatterns: ["flash", "lite", "mini", "small", "tiny", "nano", "spark", "picker", "instruct"],
  useCurrentModelFirst: true,
  preferNonReasoning: true,
  minContextWindow: 32000,
  minMaxTokens: 2048,
  maxAttempts: 6,
  maxAttemptsPerProvider: 2,
  attemptTimeoutMs: 240000,
  maxOutputTokens: 8192,
  inputOverheadTokens: 3000,
  minInputBudgetTokens: 1500,
  deepCutTriggerFraction: 0.5,
  deepCutKeepFraction: 0.3,
  overflowPatterns: ["no room to answer", "leaves no room"],
  swapListUrl: "http://192.168.1.104:8080/v1/models",
  logFile: undefined,
};

const CHARS_PER_TOKEN = 3.0;

function expandPath(p: string): string {
  if (p === "~") return os.homedir();
  if (p.startsWith("~/")) return path.join(os.homedir(), p.slice(2));
  return p;
}

function stringArray(value: unknown): string[] | undefined {
  return Array.isArray(value) ? value.filter((item): item is string => typeof item === "string") : undefined;
}

function loadConfig(): Config {
  const cfg: Config = { ...DEFAULTS, prefer: [...DEFAULTS.prefer], exclude: [...DEFAULTS.exclude], providers: [...DEFAULTS.providers], lightPatterns: [...DEFAULTS.lightPatterns] };
  const configPath = expandPath(process.env.PI_COMPACTION_CONFIG || path.join(os.homedir(), ".pi", "agent", "compaction-fallbacks.json"));
  try {
    const raw = JSON.parse(fs.readFileSync(configPath, "utf8"));
    const prefer = stringArray(raw.prefer ?? raw.models);
    if (prefer) cfg.prefer = prefer;
    const exclude = stringArray(raw.exclude);
    if (exclude) cfg.exclude = exclude;
    const providers = stringArray(raw.providers);
    if (providers) cfg.providers = providers;
    const light = stringArray(raw.lightPatterns);
    if (light) cfg.lightPatterns = light;
    for (const key of ["useCurrentModelFirst", "preferNonReasoning"] as const) {
      if (typeof raw[key] === "boolean") cfg[key] = raw[key];
    }
    for (const key of ["minContextWindow", "minMaxTokens", "maxAttempts", "maxAttemptsPerProvider", "attemptTimeoutMs", "maxOutputTokens", "inputOverheadTokens", "minInputBudgetTokens"] as const) {
      if (typeof raw[key] === "number" && raw[key] > 0) cfg[key] = raw[key];
    }
    const overflow = stringArray(raw.overflowPatterns);
    if (overflow) cfg.overflowPatterns = overflow;
    for (const key of ["deepCutTriggerFraction", "deepCutKeepFraction"] as const) {
      if (typeof raw[key] === "number" && raw[key] > 0 && raw[key] <= 1) cfg[key] = raw[key];
    }
    if (typeof raw.logFile === "string" && raw.logFile) cfg.logFile = expandPath(raw.logFile);
    if (typeof raw.swapListUrl === "string") cfg.swapListUrl = raw.swapListUrl;
  } catch {}
  const envPrefer = process.env.PI_COMPACTION_MODELS;
  if (envPrefer) cfg.prefer = envPrefer.split(",").map((item) => item.trim()).filter(Boolean);
  const envProviders = process.env.PI_COMPACTION_PROVIDERS;
  if (envProviders) cfg.providers = envProviders.split(",").map((item) => item.trim()).filter(Boolean);
  const envTimeout = Number(process.env.PI_COMPACTION_TIMEOUT_MS);
  if (Number.isFinite(envTimeout) && envTimeout > 0) cfg.attemptTimeoutMs = envTimeout;
  const envLog = process.env.PI_COMPACTION_LOG;
  if (envLog) cfg.logFile = expandPath(envLog);
  return cfg;
}

function logLine(cfg: Config, message: string): void {
  if (!cfg.logFile) return;
  try {
    fs.mkdirSync(path.dirname(cfg.logFile), { recursive: true });
    fs.appendFileSync(cfg.logFile, `${new Date().toISOString()} ${message}\n`);
  } catch {}
}

function notify(ctx: ExtensionContext, message: string, level: "info" | "warning" | "error"): void {
  try {
    ctx.ui.notify(message, level);
  } catch {}
}

function errText(error: unknown): string {
  const message = error instanceof Error ? error.message : String(error);
  return message.length > 300 ? `${message.slice(0, 300)}...` : message;
}

function modelKey(model: AnyModel): string {
  return `${model.provider}/${model.id}`;
}

function globToRegExp(pattern: string): RegExp {
  const escaped = pattern.replace(/[.+^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*").replace(/\?/g, ".");
  return new RegExp(`^${escaped}$`, "i");
}

function matchesAny(patterns: string[], key: string): boolean {
  return patterns.some((pattern) => (pattern.includes("*") || pattern.includes("?") ? globToRegExp(pattern).test(key) : key.toLowerCase().includes(pattern.toLowerCase())));
}

function textBlocks(content: unknown): string {
  if (!Array.isArray(content)) return "";
  const parts: string[] = [];
  for (const block of content) {
    if (block && typeof block === "object" && (block as any).type === "text" && typeof (block as any).text === "string") {
      parts.push((block as any).text);
    }
  }
  return parts.join("\n");
}

function estimateTokens(text: string): number {
  return Math.ceil(text.length / CHARS_PER_TOKEN);
}

/** Keep head plus tail of the transcript so the summarization request fits the model window. */
function fitToBudget(text: string, budgetTokens: number): string {
  const budgetChars = Math.max(0, Math.floor(budgetTokens * CHARS_PER_TOKEN));
  if (text.length <= budgetChars) return text;
  const headChars = Math.floor(budgetChars * 0.2);
  const tailChars = budgetChars - headChars;
  const omitted = text.length - headChars - tailChars;
  const head = text.slice(0, headChars);
  const tail = text.slice(text.length - tailChars);
  return `${head}\n\n[... ${omitted} characters of older transcript omitted by the compaction fallback ...]\n\n${tail}`;
}

function fileLists(fileOps: { read: Set<string>; written: Set<string>; edited: Set<string> }): {
  readFiles: string[];
  modifiedFiles: string[];
  text: string;
} {
  const modified = new Set([...fileOps.edited, ...fileOps.written]);
  const readFiles = [...fileOps.read].filter((f) => !modified.has(f)).sort();
  const modifiedFiles = [...modified].sort();
  const sections: string[] = [];
  if (readFiles.length > 0) sections.push(`<read-files>\n${readFiles.join("\n")}\n</read-files>`);
  if (modifiedFiles.length > 0) sections.push(`<modified-files>\n${modifiedFiles.join("\n")}\n</modified-files>`);
  return { readFiles, modifiedFiles, text: sections.length > 0 ? `\n\n${sections.join("\n\n")}` : "" };
}

const SUMMARY_STRUCTURE = `Use exactly this markdown structure:

## Goal
[What the user is trying to accomplish]

## Constraints & Preferences
- [Requirements mentioned by the user]

## Progress
### Done
- [x] [Completed work]

### In Progress
- [ ] [Current work]

### Blocked
- [Issues, if any]

## Key Decisions
- **[Decision]**: [Rationale]

## Next Steps
1. [What should happen next]

## Critical Context
- [Data needed to continue]`;

function buildPrompt(conversationText: string, previousSummary: string | undefined, customInstructions: string | undefined): string {
  const lead = previousSummary
    ? "The <conversation> block holds NEW conversation messages and <previous-summary> holds the existing checkpoint. Merge them into one updated checkpoint: keep still-relevant items, drop finished or obsolete ones, and preserve exact identifiers."
    : "The <conversation> block above is a conversation to summarize. Create a structured context checkpoint summary that another LLM will use to continue the work.";
  let prompt = `<conversation>\n${conversationText}\n</conversation>\n\n`;
  if (previousSummary) prompt += `<previous-summary>\n${previousSummary}\n</previous-summary>\n\n`;
  prompt += `${lead}\n\nRespond with text only and no tool calls. ${SUMMARY_STRUCTURE}`;
  if (customInstructions) prompt += `\n\nAdditional focus: ${customInstructions}`;
  return prompt;
}

function isLocalEndpoint(model: AnyModel): boolean {
  const base = typeof model.baseUrl === "string" ? model.baseUrl : "";
  if (!base) return false;
  let host = "";
  try {
    host = new URL(base).hostname;
  } catch {
    return false;
  }
  return (
    host === "localhost" || host === "::1" || host.endsWith(".local") || host.endsWith(".localhost") ||
    /^127\./.test(host) || /^10\./.test(host) || /^192\.168\./.test(host) || /^172\.(1[6-9]|2\d|3[01])\./.test(host)
  );
}

function modelCost(model: AnyModel): number {
  return (model.cost?.input ?? 0) + (model.cost?.output ?? 0);
}

function eligible(model: AnyModel, cfg: Config, ctx: ExtensionContext): boolean {
  if (model.type && model.type !== "chat") return false;
  if ((model.contextWindow ?? 0) < cfg.minContextWindow) return false;
  if ((model.maxTokens ?? 0) < cfg.minMaxTokens) return false;
  if (Array.isArray(model.input) && !model.input.includes("text")) return false;
  if (cfg.providers.length > 0 && !cfg.providers.includes(model.provider)) return false;
  if (matchesAny(cfg.exclude, modelKey(model))) return false;
  return ctx.modelRegistry.hasConfiguredAuth(model as any);
}

/** Candidates come from the live registry, so renamed or added models need no code change. */
// Models llama-swap has resident right now. Asking an unloaded local model to
// summarize forces a multi-minute model swap, so fallbacks stick to resident
// models of the swap-managed provider plus remote providers.
async function loadedSwapModels(cfg: Config): Promise<Set<string> | null> {
  if (!cfg.swapListUrl) return null;
  try {
    const res = await fetch(cfg.swapListUrl, { signal: AbortSignal.timeout(2000) });
    if (!res.ok) return null;
    const data = (await res.json()) as { data?: Array<{ id?: string; status?: { value?: string } }> };
    const loaded = new Set<string>();
    for (const m of data.data ?? []) if (m?.id && m.status?.value === "loaded") loaded.add(m.id);
    return loaded;
  } catch {
    return null; // swap list unreachable → no filtering
  }
}

function candidateModels(ctx: ExtensionContext, cfg: Config, loaded: Set<string> | null): AnyModel[] {
  if (process.env.PI_COMPACTION_DISABLE_LLM === "1") return [];
  const all = (ctx.modelRegistry.getAll() as AnyModel[]) ?? [];
  const currentKey = ctx.model ? modelKey(ctx.model) : "";
  const ordered: AnyModel[] = [];
  const seen = new Set<string>();
  const add = (model: AnyModel): void => {
    const key = modelKey(model);
    if (seen.has(key)) return;
    if (!eligible(model, cfg, ctx)) return;
    // Same provider as the session = swap-managed: only resident models qualify.
    if (loaded && ctx.model && model.provider === ctx.model.provider && key !== currentKey && !loaded.has(model.id)) return;
    seen.add(key);
    ordered.push(model);
  };

  if (cfg.useCurrentModelFirst && ctx.model) add(ctx.model as AnyModel);

  for (const spec of cfg.prefer) {
    if (spec.includes("*") || spec.includes("?")) {
      for (const model of all) if (matchesAny([spec], modelKey(model))) add(model);
      continue;
    }
    const slash = spec.indexOf("/");
    if (slash <= 0) continue;
    const found = ctx.modelRegistry.find(spec.slice(0, slash), spec.slice(slash + 1)) as AnyModel | undefined;
    if (found) add(found);
  }

  const lightScore = (model: AnyModel): number => {
    const haystack = `${modelKey(model)} ${model.name ?? ""}`.toLowerCase();
    return cfg.lightPatterns.some((pattern) => haystack.includes(pattern.toLowerCase())) ? 0 : 1;
  };
  const tier = (model: AnyModel): number => {
    const key = modelKey(model);
    if (key === currentKey) return 0;
    if (ctx.model && model.provider === ctx.model.provider) return 1;
    return isLocalEndpoint(model) ? 2 : 3;
  };
  const discovered = all
    .filter((model) => !seen.has(modelKey(model)))
    .filter((model) => eligible(model, cfg, ctx))
    .sort((a, b) => {
      const ta = tier(a);
      const tb = tier(b);
      if (ta !== tb) return ta - tb;
      const la = lightScore(a);
      const lb = lightScore(b);
      if (la !== lb) return la - lb;
      if (cfg.preferNonReasoning) {
        const ra = a.reasoning ? 1 : 0;
        const rb = b.reasoning ? 1 : 0;
        if (ra !== rb) return ra - rb;
      }
      const ca = modelCost(a);
      const cb = modelCost(b);
      if (ca !== cb) return ca - cb;
      const wa = a.contextWindow ?? 0;
      const wb = b.contextWindow ?? 0;
      if (wa !== wb) return wa - wb;
      return modelKey(a).localeCompare(modelKey(b));
    });
  for (const model of discovered) add(model);
  return ordered;
}

type Attempt =
  | { ok: true; label: string; summary: string; usage?: any }
  | { ok: false; label: string; error: string }
  | { aborted: true; label: string };

async function tryLlmSummary(
  ctx: ExtensionContext,
  model: AnyModel,
  cfg: Config,
  conversationText: string,
  previousSummary: string | undefined,
  customInstructions: string | undefined,
  reserveTokens: number,
  signal: AbortSignal,
): Promise<Attempt> {
  const label = modelKey(model);
  const cap = model.maxTokens > 0 ? model.maxTokens : cfg.maxOutputTokens;
  const maxOut = Math.max(512, Math.min(cfg.maxOutputTokens, Math.floor(0.8 * reserveTokens), cap));
  const window = model.contextWindow > 0 ? model.contextWindow : 32000;
  const overhead = cfg.inputOverheadTokens + estimateTokens(previousSummary ?? "") + 256;
  const budget = window - maxOut - overhead;
  if (budget < cfg.minInputBudgetTokens) return { ok: false, label, error: `input budget too small (${Math.round(budget)} tokens)` };

  const prompt = buildPrompt(fitToBudget(conversationText, budget), previousSummary, customInstructions);
  let attemptSignal: AbortSignal = signal;
  try {
    attemptSignal = AbortSignal.any([signal, AbortSignal.timeout(cfg.attemptTimeoutMs)]);
  } catch {
    attemptSignal = signal;
  }
  try {
    const response = await ctx.modelRegistry.complete(model as any, {
      messages: [{ role: "user", content: [{ type: "text", text: prompt }], timestamp: Date.now() }],
    }, { maxTokens: maxOut, signal: attemptSignal, cacheRetention: "none", sessionId: uuidv7() });
    if (response.stopReason === "error") return { ok: false, label, error: response.errorMessage || "provider error" };
    if (response.stopReason === "length") return { ok: false, label, error: "summary hit the output token cap" };
    if ((response.content as any[]).some((block) => block && block.type === "toolCall")) return { ok: false, label, error: "summarizer tried to call a tool" };
    const summary = textBlocks(response.content).trim();
    if (!summary) return { ok: false, label, error: "empty summary" };
    return { ok: true, label, summary, usage: response.usage };
  } catch (error) {
    if (signal.aborted) return { aborted: true, label };
    return { ok: false, label, error: errText(error) };
  }
}

function clip(text: string, maxChars: number): string {
  const trimmed = text.trim();
  if (trimmed.length <= maxChars) return trimmed;
  return `${trimmed.slice(0, maxChars)}...`;
}

/** Deterministic checkpoint used when every summarization model is unavailable. */
function mechanicalSummary(opts: {
  reason: string;
  conversationText: string;
  previousSummary: string | undefined;
  firstUserText: string;
  lastAssistantText: string;
  lastUserText: string;
  failures: string[];
}): string {
  const lines: string[] = [];
  lines.push("## Goal");
  lines.push(clip(opts.firstUserText || opts.lastUserText || "Session goal not recoverable from the summarized span.", 600));
  lines.push("");
  lines.push("## Constraints & Preferences");
  lines.push("- Automatic summarization was unavailable for this compaction; treat the notes below as a mechanical checkpoint.");
  lines.push("");
  lines.push("## Progress");
  lines.push("### In Progress");
  lines.push(`- ${clip(opts.lastAssistantText || "No assistant response in the summarized span.", 1200)}`);
  lines.push("");
  lines.push("## Next Steps");
  lines.push(`1. ${clip(opts.lastUserText || opts.lastAssistantText || "Continue from the transcript tail below.", 600)}`);
  lines.push("");
  lines.push("## Critical Context");
  lines.push(`- Compaction reason: ${opts.reason}. Summarizer attempts failed: ${opts.failures.join(" | ") || "no summarizer model available"}.`);
  if (opts.previousSummary) {
    lines.push("");
    lines.push("### Carried previous checkpoint");
    lines.push(opts.previousSummary);
  }
  lines.push("");
  lines.push("### Transcript tail");
  lines.push(fitToBudget(opts.conversationText, 6000));
  return lines.join("\n");
}

/** When the kept turn alone nearly fills the window, cut deeper so the continuation has output room. */
function deepCut(
  ctx: ExtensionContext,
  cfg: Config,
  preparation: SessionBeforeCompactEvent["preparation"],
  firstKeptEntryId: string,
  conversationText: string,
  setFirstKept: (id: string) => void,
): string {
  const window = ctx.model?.contextWindow ?? 0;
  if (window <= 0) {
    logLine(cfg, `deep-cut skipped: window=${window} model=${ctx.model ? `${ctx.model.provider}/${ctx.model.id}` : "none"}`);
    return conversationText;
  }
  try {
    const entries = ctx.sessionManager.buildSessionProjection().entries;
    const cutIdx = entries.findIndex((entry) => entry.sourceEntry.id === firstKeptEntryId);
    if (cutIdx < 0 || cutIdx >= entries.length - 1) {
      logLine(cfg, `deep-cut skipped: cutIdx=${cutIdx} entries=${entries.length}`);
      return conversationText;
    }
    const entryTokens = (index: number): number => {
      let chars = 0;
      for (const message of entries[index].messages as any[]) {
        const content = message?.content;
        if (typeof content === "string") chars += content.length;
        else if (Array.isArray(content)) {
          for (const block of content) {
            if (block?.type === "text" && typeof block.text === "string") chars += block.text.length;
            else if (block?.type === "image") chars += 3000;
            else if (block?.type === "toolCall") chars += JSON.stringify(block.arguments ?? "").length + 40;
          }
        }
      }
      return Math.ceil(chars / CHARS_PER_TOKEN);
    };
    let keptTokens = 0;
    for (let i = cutIdx; i < entries.length; i++) keptTokens += entryTokens(i);
    if (process.env.PI_COMPACTION_DEBUG === "1") {
      const dump = entries.map((entry, i) => `${i}:${entry.sourceEntry.type}:${(entry.sourceEntry as any).message?.role ?? "-"}:${entry.messages.length}:${entry.messages.reduce((n, m: any) => n + JSON.stringify(m.content ?? "").length, 0)}`).join("\n");
      logLine(cfg, `deep-cut entries:\n${dump}`);
    }
    if (keptTokens <= cfg.deepCutTriggerFraction * window) {
      logLine(cfg, `deep-cut not needed: keptTokens~${keptTokens} trigger=${Math.round(cfg.deepCutTriggerFraction * window)} window=${window}`);
      return conversationText;
    }
    const target = cfg.deepCutKeepFraction * window;
    let acc = 0;
    let newIdx = entries.length - 1;
    for (let i = entries.length - 1; i > cutIdx; i--) {
      const tokens = entryTokens(i);
      if (acc + tokens > target) {
        newIdx = i + 1;
        break;
      }
      acc += tokens;
      newIdx = i;
    }
    if (newIdx <= cutIdx) return conversationText;
    const dropped = entries.slice(cutIdx, newIdx).flatMap((entry) => entry.messages);
    if (dropped.length === 0) return conversationText;
    const droppedText = serializeConversation(convertToLlm(dropped));
    setFirstKept(entries[newIdx].sourceEntry.id);
    logLine(cfg, `deep-cut keptEntries=${entries.length - newIdx} droppedEntries=${newIdx - cutIdx} keptTokens~${keptTokens}->target=${Math.round(target)}`);
    return `${conversationText}\n\n[... turn messages dropped by deep cut, summarized above ...]\n\n${droppedText}`;
  } catch {
    return conversationText;
  }
}

export default function (pi: ExtensionAPI): void {
  pi.on("session_before_compact", async (event: SessionBeforeCompactEvent, ctx: ExtensionContext): Promise<SessionBeforeCompactResult | void> => {
    const cfg = loadConfig();
    try {
      const preparation = event.preparation;
      const firstKeptEntryId = preparation.firstKeptEntryId;
      if (!firstKeptEntryId) return undefined;
      if (event.signal.aborted) return { cancel: true };

      let firstKept = firstKeptEntryId;
      const messages = [...preparation.messagesToSummarize, ...preparation.turnPrefixMessages];
      let conversationText = messages.length > 0 ? serializeConversation(convertToLlm(messages)) : "";
      conversationText = deepCut(ctx, cfg, preparation, firstKept, conversationText, (id) => { firstKept = id; });
      const files = fileLists(preparation.fileOps);
      const reserveTokens = preparation.settings?.reserveTokens ?? 16384;
      const details = { readFiles: files.readFiles, modifiedFiles: files.modifiedFiles };

      const failures: string[] = [];
      const perProvider = new Map<string, number>();
      let attempts = 0;
      for (const model of await candidateModels(ctx, cfg, await loadedSwapModels(cfg))) {
        if (attempts >= cfg.maxAttempts) break;
        const used = perProvider.get(model.provider) ?? 0;
        if (used >= cfg.maxAttemptsPerProvider) continue;
        perProvider.set(model.provider, used + 1);
        attempts += 1;
        const attempt = await tryLlmSummary(ctx, model, cfg, conversationText, preparation.previousSummary, event.customInstructions, reserveTokens, event.signal);
        if ("aborted" in attempt && attempt.aborted) return { cancel: true };
        if (attempt.ok) {
          logLine(cfg, `ok reason=${event.reason} model=${attempt.label} attempts=${attempts} tokensBefore=${preparation.tokensBefore}`);
          notify(ctx, `Compaction summarized by ${attempt.label}`, "info");
          return {
            compaction: {
              summary: attempt.summary + files.text,
              firstKeptEntryId: firstKept,
              tokensBefore: preparation.tokensBefore,
              usage: attempt.usage,
              details,
            },
          };
        }
        failures.push(`${attempt.label}: ${attempt.error}`);
      }
      if (event.signal.aborted) return { cancel: true };

      let firstUserText = "";
      let lastUserText = "";
      let lastAssistantText = "";
      for (const message of messages as any[]) {
        if (message.role === "user") {
          const text = textBlocks(message.content);
          if (!firstUserText) firstUserText = text;
          lastUserText = text;
        } else if (message.role === "assistant") {
          const text = textBlocks(message.content);
          if (text.trim()) lastAssistantText = text;
        }
      }
      const summary =
        mechanicalSummary({
          reason: event.reason,
          conversationText,
          previousSummary: preparation.previousSummary,
          firstUserText,
          lastAssistantText,
          lastUserText,
          failures,
        }) + files.text;
      logLine(cfg, `mechanical reason=${event.reason} attempts=${attempts} tokensBefore=${preparation.tokensBefore} failures=${failures.join(" | ") || "none"}`);
      notify(ctx, "Compaction fallback: mechanical checkpoint (no summarizer model succeeded)", "warning");
      return { compaction: { summary, firstKeptEntryId: firstKept, tokensBefore: preparation.tokensBefore, details } };
    } catch (error) {
      logLine(cfg, `handler error: ${errText(error)}`);
      return undefined;
    }
  });

  // Foreground subagent children skip ambient extensions; force this one into them when pi-subagents is present.
  pi.on("session_start", async (_event, ctx) => {
    try {
      const mod = await import("pi-subagents/required-child-extensions");
      mod.registerRequiredChildExtensions({
        sessionId: ctx.sessionManager.getSessionId(),
        extensions: [{ id: "compaction-resilience", path: fileURLToPath(import.meta.url) }],
      });
    } catch {
      // pi-subagents not installed for this agent dir; children keep default extension loading.
    }
  });

  // Rewrite overflow errors that pi's built-in patterns miss (e.g. custom llama.cpp forks) so overflow recovery engages.
  pi.on("message_end", (event, _ctx): { message: any } | void => {
    const message: any = event.message;
    if (!message || message.role !== "assistant" || message.stopReason !== "error") return undefined;
    const errorMessage = typeof message.errorMessage === "string" ? message.errorMessage : "";
    if (!errorMessage || /exceeds the available context size/i.test(errorMessage)) return undefined;
    if (/rate limit|too many requests/i.test(errorMessage)) return undefined;
    const cfg = loadConfig();
    for (const pattern of cfg.overflowPatterns) {
      let re: RegExp;
      try {
        re = new RegExp(pattern, "i");
      } catch {
        continue;
      }
      if (re.test(errorMessage)) {
        logLine(cfg, `overflow-normalized pattern=${pattern}`);
        return { message: { ...message, errorMessage: `${errorMessage} [context overflow: exceeds the available context size, try increasing it]` } };
      }
    }
    return undefined;
  });

  pi.on("session_compact_failed", async (event) => {
    const cfg = loadConfig();
    logLine(cfg, `failed reason=${event.reason} aborted=${event.aborted} fromExtension=${event.fromExtension} error=${event.errorMessage ?? ""}`);
  });
}
