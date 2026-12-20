#!/usr/bin/env python3
"""Start the quality-bench web UI and API."""
import argparse
import os
import sys
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from webapp.server import App, Handler, Server  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", help="config file")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8766)
    p.add_argument("--bench-host", help="default inference host of the run form")
    p.add_argument("--bench-port", type=int, help="default inference port")
    p.add_argument("--swap-config", help="llama-swap config.yml path")
    p.add_argument("--allow-remote", action="store_true")
    p.add_argument("--max-sse-clients", type=int, default=32)
    p.add_argument("--max-body-bytes", type=int, default=1048576)
    p.add_argument("--ui-settings", help="path to the UI preferences JSON")
    p.add_argument("--no-browser", action="store_true")
    args = p.parse_args()

    if args.host not in ("127.0.0.1", "localhost", "::1") and not args.allow_remote:
        print("error: refusing a non-loopback bind without --allow-remote", file=sys.stderr)
        return 2
    if args.config:
        os.environ["QUALITY_BENCH_CONFIG"] = os.path.abspath(args.config)
    app = App(host=args.bench_host, port=args.bench_port,
              allow_remote=args.allow_remote, max_sse_clients=args.max_sse_clients,
              max_body=args.max_body_bytes, ui_settings=args.ui_settings,
              swap_config=args.swap_config)
    app.start_queue_worker()
    Handler.timeout = 60
    server = Server((args.host, args.port), Handler)
    server.app = app
    url = f"http://{args.host}:{args.port}/"
    print(f"quality-bench web {url}")
    print(f"config: {app.config_path or '-'}  runs: {app.cfg.get('host')}:{app.cfg.get('port')}")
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
