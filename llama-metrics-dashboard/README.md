# llama-metrics-dashboard

Browser dashboard for the [`llama-metrics`](../llama-metrics/) service: live
per-GPU generation and prompt-processing rates, MTP acceptance, hardware state,
session aggregates and the recent request log.

The page is a single self-contained HTML file served by `llama_metrics.py` at
`http://<server>:8090/`. It has no build step, no npm dependencies and no
external network requests; it polls the server's JSON endpoints once per
second. Two tabs share the header, theme picker and status pill:

- **Live**: live hero summary, a 30-second CPU/RAM system strip, per-device
  model configuration cards (context, draft tokens, reasoning, KV cache, spec,
  batch, sampling and engine flags from llama-swap, one card per loaded GPU or
  CPU lane), per-device KPI cards, device cards
  for every GPU and CPU-only lane (each with its own prefill/decode chart,
  histograms and hardware stats), and the recent request table with GPU/model
  filters, column resizing and pagination.
- **Statistics**: time-range picker plus KPIs, token split, per-period token /
  request bars, per-model-and-GPU breakdown, per-request performance
  percentiles, speed-over-time lines and requests-by-hour chart. Statistics are
  computed from the server's rolling request log (the 500 most recent requests).

## Layout

```
llama-metrics-dashboard/
└── dashboard.html             # self-contained HTML + CSS + JS dashboard
```

## Data sources

The header has the Valinor-style theme picker: Classic, Soft Dark, Soft Light,
Soft Blue Dark, Soft Blue Light and Dark Purple (persisted in `localStorage`
under `llama-metrics-theme`; legacy `light`/`dark` values map to Soft Light /
Classic). Charts, badges, tables and the system strip use the selected palette.

The dashboard consumes the same endpoints as the pi status-bar extension plus
the request log:

| Endpoint | Content |
|----------|---------|
| `GET /perf` | live generation / prompt tok/s, MTP %, active model, realtime state |
| `GET /stats` | per-GPU session histograms and n / mean / p95 aggregates |
| `GET /model-config` | effective llama-swap launch config for running models (context, KV, draft tokens/model, reasoning, batch, sampling, engine flags) |
| `GET /gpu` | GPU util, temperatures, VRAM, power, fan |
| `GET /sys` | CPU load / temperature / power, RAM usage |
| `GET /requests` | recent completed requests (up to 500; model, request id, PP/TG tokens and tok/s, VRAM hit, MTP, finish) |

The **Recent requests** table keeps the newest 500 rows, filters across the full
500 by model from the Model header selector, and paginates the filtered result
(25/50/100 rows per page) rather than paginating only the current page.

## Deployment

The dashboard is installed together with the metrics server:

```bash
cd ../llama-metrics
./install.sh install
./install.sh deploy --host ryzen5800 --user timoti
```

`install.sh` copies `dashboard.html` next to `llama_metrics.py`; the server
looks for it in this order: `LLAMA_METRICS_DASHBOARD` env path, `dashboard_html`
in `config.json`, the installed copy next to `llama_metrics.py`, then this
sibling project directory when running from the repository checkout.

Open `http://ryzen5800:8090/` in a browser after deployment.
