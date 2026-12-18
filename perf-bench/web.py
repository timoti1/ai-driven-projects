#!/usr/bin/env python3
"""Start the perf-bench web UI and API."""
import argparse
import os
import sys
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perfbench import config  # noqa: E402
from perfbench.clients import HERE  # noqa: E402
from perfbench.clients.web.server import App, Handler  # noqa: E402
from http.server import ThreadingHTTPServer  # noqa: E402


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", help="config file")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--results-root", action="append", default=[])
    p.add_argument("--profile-dir", action="append", default=[])
    p.add_argument("--allow-remote", action="store_true")
    p.add_argument("--allow-literal-key", action="store_true")
    p.add_argument("--max-sse-clients", type=int, default=64)
    p.add_argument("--max-body-bytes", type=int, default=1048576)
    p.add_argument("--job-buffer", type=int, default=2000)
    p.add_argument("--socket-timeout", type=int, default=60)
    p.add_argument("--ui-settings", help="path to the UI preferences JSON")
    p.add_argument("--no-browser", action="store_true")
    args = p.parse_args()

    if args.host not in ("127.0.0.1", "localhost", "::1") and not args.allow_remote:
        print("error: refusing a non-loopback bind without --allow-remote", file=sys.stderr)
        return 2
    cfg_path = config.find_config(args.config)
    cfg = config.load_config(cfg_path)
    # history roots: CLI flag, else config "roots", else the repo results dir
    roots = args.results_root or cfg.get("roots") or [os.path.join(HERE, "results")]
    roots = [r if os.path.isabs(r) else os.path.normpath(os.path.join(HERE, r))
             for r in roots]
    app = App(cfg, cfg_path, roots, allow_remote=args.allow_remote,
              allow_literal_key=args.allow_literal_key,
              profile_dirs=args.profile_dir, max_sse_clients=args.max_sse_clients,
              max_body=args.max_body_bytes, job_buffer=args.job_buffer,
              ui_settings_path=args.ui_settings)
    app.start_queue_worker()
    Handler.timeout = args.socket_timeout
    server = Server((args.host, args.port), Handler)
    server.app = app
    url = f"http://{args.host}:{args.port}/"
    print(f"perf-bench web {url}")
    print(f"config: {cfg_path or '-'}  roots: {', '.join(app.roots)}")
    if app.recovered:
        print(f"recovered journals: {', '.join(app.recovered)}")
    if not args.no_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("stopping")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
