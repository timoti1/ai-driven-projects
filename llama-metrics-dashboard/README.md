# llama-metrics-dashboard

Browser dashboard for the [`llama-metrics`](../llama-metrics/) service: live
per-GPU generation and prompt-processing rates, MTP acceptance, hardware state,
session aggregates and the recent request log.

The page is a single self-contained HTML file served by `llama_metrics.py` at
`http://<server>:8090/`. It has no build step, no npm dependencies and no
external network requests; it polls the server's JSON endpoints once per
second. The page is laid out in lanes: each GPU lane has a scrolling 30-second
token-generation/prompt-processing chart above its metrics card, and the System
lane has a matching 30-second CPU/RAM chart above the system metrics.

## Layout

```
llama-metrics-dashboard/
└── dashboard.html             # self-contained HTML + CSS + JS dashboard
```

## Data sources

The header has a Light/Dark theme toggle (persisted in `localStorage`, initial
choice follows the OS preference). The light palette mirrors the quality-bench
web UI: `#f6f7f9` background, white cards, `#e4e4e7` borders, `#18181b` ink
and `#2563eb` accent, including theme-aware chart lines, fills and grids.

The dashboard consumes the same endpoints as the pi status-bar extension plus
the request log:

| Endpoint | Content |
|----------|---------|
| `GET /perf` | live generation / prompt tok/s, MTP %, active model, realtime state |
| `GET /stats` | per-GPU session histograms and n / mean / p95 aggregates |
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
./install.sh deploy --host 192.168.1.104 --user timoti
```

`install.sh` copies `dashboard.html` next to `llama_metrics.py`; the server
looks for it in this order: `LLAMA_METRICS_DASHBOARD` env path, `dashboard_html`
in `config.json`, the installed copy next to `llama_metrics.py`, then this
sibling project directory when running from the repository checkout.

Open `http://192.168.1.104:8090/` in a browser after deployment.
