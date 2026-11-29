"""Structured run progress sinks used by CLI, TUI and the web job manager."""
from __future__ import annotations


class Reporter:
    """Default no-op reporter; clients override what they need."""

    def log(self, message: str) -> None:
        pass

    def row(self, row: dict) -> None:
        pass

    def progress(self, **counters) -> None:
        pass

    def status(self, status: str, **extra) -> None:
        pass


class ConsoleReporter(Reporter):
    def __init__(self, stream=None):
        self.stream = stream

    def log(self, message: str) -> None:
        print(message, file=self.stream, flush=True)

    def row(self, row: dict) -> None:
        from perfbench import report
        print("  " + report.fmt_row(row), file=self.stream, flush=True)


class CollectingReporter(Reporter):
    """Collects events for tests and in-process clients."""

    def __init__(self):
        self.logs: list[str] = []
        self.rows: list[dict] = []
        self.progress_events: list[dict] = []

    def log(self, message: str) -> None:
        self.logs.append(message)

    def row(self, row: dict) -> None:
        self.rows.append(row)

    def progress(self, **counters) -> None:
        self.progress_events.append(counters)
