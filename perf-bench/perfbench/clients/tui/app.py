"""Terminal client: full-screen when possible, line mode otherwise."""
from __future__ import annotations

import os
import queue
import sys
import threading
import time

from perfbench import config, history, options, plan as plan_mod, runner
from perfbench.clients import HERE
from perfbench.reporting import Reporter

FIELDS = [
    ("targets", "Target(s)", "local or host:port, comma separated"),
    ("host", "Host", "127.0.0.1"),
    ("port", "Port", "8080"),
    ("scheme", "Scheme", "http"),
    ("model", "Model", "model id"),
    ("tests", "Suites", "full"),
    ("tag", "Tag", ""),
    ("repeat", "Repetitions", "3"),
    ("timeout", "Timeout", "600"),
    ("gpu", "GPU", "auto"),
    ("out", "Results dir", "results"),
]


class QueueReporter(Reporter):
    def __init__(self, q: queue.Queue):
        self.q = q

    def log(self, message):
        self.q.put(("log", message))

    def row(self, row):
        self.q.put(("row", row))

    def progress(self, **counters):
        self.q.put(("progress", counters))

    def status(self, status, **extra):
        self.q.put(("status", (status, extra)))


class Tui:
    def __init__(self, cfg, presets, results_root):
        self.cfg = cfg
        self.presets = presets
        self.values = {k: "" for k, _, _ in FIELDS}
        self.values["targets"] = "local" if "local" in presets else ""
        self.values["host"] = str(cfg.get("host", "127.0.0.1"))
        self.values["port"] = str(cfg.get("port", 8080))
        self.values["scheme"] = str(cfg.get("scheme", "http"))
        self.values["tests"] = ",".join(cfg.get("tests", ["full"])) if isinstance(cfg.get("tests"), list) else str(cfg.get("tests", "full"))
        self.values["tag"] = str(cfg.get("tag", ""))
        self.values["repeat"] = str(cfg.get("repeat", 3))
        self.values["timeout"] = str(cfg.get("timeout", 600))
        self.values["gpu"] = str(cfg.get("gpu", "auto"))
        self.values["out"] = str(cfg.get("out", "results"))
        self.values["model"] = str(cfg.get("model", ""))
        self.history = history.History([results_root])
        self.screen = "run"
        self.selected = 0
        self.logs = []
        self.rows = []
        self.job_status = "idle"
        self.cancel_event = None
        self.queue = queue.Queue()
        self.history_entries = []

    # ---- actions ---------------------------------------------------------
    def request(self):
        req = {}
        for k, _, _ in FIELDS:
            v = self.values.get(k, "")
            if v:
                req[k] = v
        if req.get("targets") and req.get("host") == "127.0.0.1" and req.get("port") == "8080":
            for k in ("host", "port", "scheme"):
                req.pop(k, None)
        return req

    def start_run(self):
        if self.job_status == "running":
            return
        try:
            plan = plan_mod.build(self.request(), self.cfg, self.presets, root=HERE)
        except Exception as exc:
            self.logs.append(f"error: {exc}")
            return
        self.cancel_event = threading.Event()
        self.job_status = "running"
        self.logs = [f"target {t['base']} model={t.get('model', '')}" for t in plan.targets]
        q = self.queue

        def work():
            try:
                result = runner.execute(plan, QueueReporter(q),
                                        cancel_event=self.cancel_event, client="tui")
                q.put(("done", result))
            except Exception as exc:
                q.put(("error", f"{type(exc).__name__}: {exc}"))

        threading.Thread(target=work, daemon=True).start()

    def drain(self):
        while True:
            try:
                kind, payload = self.queue.get_nowait()
            except queue.Empty:
                return
            if kind == "log":
                self.logs.append(payload)
                self.logs[:] = self.logs[-500:]
            elif kind == "row":
                self.rows.append(payload)
            elif kind == "status":
                status, _ = payload
                self.job_status = "idle" if status in ("completed", "failed", "cancelled") else status
            elif kind == "done":
                self.job_status = payload.get("status", "completed")
                self.logs.append(f"saved -> {payload.get('json')}")
            elif kind == "error":
                self.job_status = "failed"
                self.logs.append(payload)

    def load_history(self):
        self.history_entries, _ = self.history.scan()

    # ---- curses ----------------------------------------------------------
    def curses_main(self):
        import curses
        def loop(stdscr):
            curses.curs_set(0)
            stdscr.timeout(150)
            while True:
                self.drain()
                self.draw(stdscr)
                ch = stdscr.getch()
                if ch == -1:
                    continue
                if ch in (ord("q"), 27):
                    if self.job_status == "running":
                        self.logs.append("press q again to quit while running")
                        stdscr.timeout(600)
                        if stdscr.getch() in (ord("q"), 27):
                            if self.cancel_event:
                                self.cancel_event.set()
                            return
                        stdscr.timeout(150)
                        continue
                    return
                if ch in (ord("h"),):
                    self.screen = "history"
                    self.load_history()
                    self.selected = 0
                elif ch in (ord("b"),):
                    self.screen = "run"
                elif ch in (ord("r"),) and self.screen == "run":
                    self.start_run()
                elif ch in (ord("c"),) and self.job_status == "running":
                    if self.cancel_event:
                        self.cancel_event.set()
                    self.logs.append("cancelling...")
                elif ch in (curses.KEY_DOWN, ord("j")):
                    self.selected = min(self.selected + 1, self.max_selected() - 1)
                elif ch in (curses.KEY_UP, ord("k")):
                    self.selected = max(self.selected - 1, 0)
                elif ch in (10, 13, curses.KEY_ENTER):
                    if self.screen == "run":
                        self.edit_field(stdscr)
                    elif self.screen == "history" and self.history_entries:
                        self.values["_detail"] = self.history_entries[self.selected]["run_id"]
                        self.screen = "detail"
                elif ch == curses.KEY_RESIZE:
                    stdscr.clear()
                try:
                    stdscr.refresh()
                except Exception:
                    return
        curses.wrapper(loop)

    def max_selected(self):
        if self.screen == "run":
            return len(FIELDS)
        if self.screen == "history":
            return max(1, len(self.history_entries))
        return 1

    def draw(self, stdscr):
        stdscr.erase()
        h, w = stdscr.getmaxyx()
        title = f" perf-bench 0.2 | {self.screen} | job: {self.job_status} "
        stdscr.attron(__import__("curses").A_REVERSE)
        stdscr.addnstr(0, 0, title.ljust(w), w)
        stdscr.attroff(__import__("curses").A_REVERSE)
        if self.screen == "run":
            line = 2
            for i, (key, label, hint) in enumerate(FIELDS):
                mark = ">" if i == self.selected else " "
                text = f"{mark} {label:<16} {self.values.get(key, '')}"
                if i == self.selected:
                    stdscr.attron(__import__("curses").A_BOLD)
                stdscr.addnstr(line, 1, text, w - 2)
                if i == self.selected:
                    stdscr.attroff(__import__("curses").A_BOLD)
                line += 1
            line += 1
            if self.job_status != "idle":
                stdscr.addnstr(line, 1, f"rows: {len(self.rows)}  logs: {len(self.logs)}", w - 2)
                line += 1
            for text in self.logs[-(h - line - 3):]:
                stdscr.addnstr(line, 1, str(text)[:w - 2], w - 2)
                line += 1
        elif self.screen == "history":
            stdscr.addnstr(2, 1, f"{'root':<24} {'run':<18} {'status':<10} {'decode':>8} {'model':<20}", w - 2)
            for i, e in enumerate(self.history_entries[:h - 5]):
                mark = ">" if i == self.selected else " "
                text = (f"{mark} {e['root'][:23]:<23} {e['run_id'][:17]:<17} "
                        f"{e['status']:<10} {(e['metrics'].get('decode_tps') or 0):8.1f} "
                        f"{e['model'][:20]}")
                if i == self.selected:
                    stdscr.attron(__import__("curses").A_BOLD)
                stdscr.addnstr(3 + i, 1, text, w - 2)
                if i == self.selected:
                    stdscr.attroff(__import__("curses").A_BOLD)
        elif self.screen == "detail":
            rid = self.values.get("_detail", "")
            entry = next((e for e in self.history_entries if e["run_id"] == rid), None)
            if entry:
                lines = [f"run {entry['run_id']}  root {entry['root']}",
                         f"target {entry['target']}", f"model {entry['model']}",
                         f"status {entry['status']}  rows {entry['rows']}",
                         f"engine {entry['engine']}", ""]
                lines += [f"{k}: {v}" for k, v in entry["metrics"].items()]
                for i, text in enumerate(lines[:h - 3]):
                    stdscr.addnstr(2 + i, 1, text, w - 2)
        stdscr.attron(__import__("curses").A_REVERSE)
        footer = " arrows move  Enter edit/open  r run  c cancel  h history  b back  q quit "
        stdscr.addnstr(h - 1, 0, footer.ljust(w), w)
        stdscr.attroff(__import__("curses").A_REVERSE)

    def edit_field(self, stdscr):
        import curses
        key, label, hint = FIELDS[self.selected]
        h, w = stdscr.getmaxyx()
        curses.curs_set(1)
        curses.echo()
        stdscr.addnstr(h - 2, 0, f"{label} ({hint}): ".ljust(w), w)
        try:
            value = stdscr.getstr(h - 2, min(len(label) + len(hint) + 5, w - 2), 200).decode(errors="replace")
            if value != "":
                self.values[key] = value
        finally:
            curses.noecho()
            curses.curs_set(0)

    # ---- plain fallback --------------------------------------------------
    def plain_main(self):
        print("perf-bench TUI (plain mode). Commands: run, history, detail <n>, set <field> <value>, quit")
        while True:
            try:
                line = input("pb> ").strip()
            except (EOFError, KeyboardInterrupt):
                return
            if not line:
                continue
            cmd, *rest = line.split(maxsplit=1)
            if cmd in ("quit", "q"):
                return
            if cmd == "set" and rest:
                kv = rest[0].split(maxsplit=1)
                if len(kv) == 2:
                    self.values[kv[0]] = kv[1]
            elif cmd == "show":
                for k, _, _ in FIELDS:
                    print(f"{k}: {self.values.get(k, '')}")
            elif cmd == "run":
                self.start_run()
                while self.job_status == "running":
                    self.drain()
                    time.sleep(0.2)
                self.drain()
                print(self.job_status)
                for text in self.logs[-20:]:
                    print(text)
            elif cmd == "history":
                self.load_history()
                for i, e in enumerate(self.history_entries[:30]):
                    print(i, e["root"], e["run_id"], e["status"], e["metrics"].get("decode_tps"))
            elif cmd == "detail" and rest:
                self.load_history()
                try:
                    e = self.history_entries[int(rest[0])]
                    for k, v in e.items():
                        print(f"{k}: {v}")
                except (ValueError, IndexError):
                    print("bad index")
            elif cmd in ("help", "?"):
                print("set <field> <value> | show | run | history | detail <n> | quit")
            else:
                print("unknown command; type help")
