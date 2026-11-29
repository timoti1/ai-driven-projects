"""Results persistence: per-run JSON + shared runs.csv + console formatting."""
FIELDS = ["ts", "tag", "run_id", "target", "model", "test", "phase", "depth",
          "metric", "value", "first_token_s", "detail", "gpu_delta_mb",
          "repeat", "variant", "engine"]


def fmt_row(r):
    var = f" [{r['variant']}]" if r.get("variant") else ""
    return (f"{r['test']:<28}{var} d={r['depth']:<6} {r['metric']}={r['value']:<8} "
            f"{r.get('detail', '')}")


def save(rows, out_dir, tag, run_id):
    """Compatibility wrapper: all writes go through the atomic results module."""
    from perfbench import results
    return results.save(rows, out_dir, tag, run_id)
