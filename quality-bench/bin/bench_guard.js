// Enforce a bounded default timeout for every benchmark bash command.
export default function (pi) {
  const raw = Number(process.env.BENCH_TOOL_TIMEOUT || 180);
  const limit = Number.isFinite(raw) && raw > 0 ? raw : 180;
  pi.on("tool_call", async (event) => {
    if (event.toolName !== "bash" || !event.input || typeof event.input !== "object") return;
    const current = Number(event.input.timeout);
    if (!Number.isFinite(current) || current <= 0 || current > limit) {
      event.input.timeout = limit;
    }
  });
}
