"""Deterministic OpenAI-compatible server used by tests."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FakeHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/health"):
            return self._json({"status": "ok"})
        if self.path.startswith("/v1/models"):
            return self._json({"data": [{"id": "fake-model", "owned_by": "test",
                                         "created": 1}]})
        if self.path.startswith("/props"):
            return self._json({"model_alias": "fake-model", "build_info": "b-test",
                               "model_ftype": "Q4_K_M"})
        return self._json({"error": "not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        if self.path.startswith("/tokenize"):
            return self._json({"tokens": list(range(max(1, len(body.get("content", "")) // 4)))})
        if self.path.startswith("/v1/chat/completions"):
            prompt = str(body.get("messages", [{}])[0].get("content", ""))
            prompt_n = max(1, len(prompt) // 4)
            gen_n = int(body.get("max_tokens") or 8)
            if body.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                for i in range(min(gen_n, 4)):
                    chunk = {"choices": [{"delta": {"content": f"tok{i} "}}]}
                    self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
                    time.sleep(0.05)
                usage = {"completion_tokens": min(gen_n, 4), "prompt_tokens": prompt_n}
                self.wfile.write(("data: " + json.dumps(
                    {"choices": [], "usage": usage}) + "\n\n").encode())
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()
                return
            return self._json({
                "choices": [{"message": {"content": "ok"}}],
                "timings": {"prompt_n": prompt_n, "predicted_n": gen_n,
                            "prompt_per_second": 800.0,
                            "predicted_per_second": 50.0,
                            "cache_n": 0, "draft_n": 10, "draft_n_accepted": 6},
                "usage": {"prompt_tokens": prompt_n, "completion_tokens": gen_n},
            })
        return self._json({"error": "not found"}, 404)


class FakeServer:
    def __init__(self):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), FakeHandler)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    @property
    def port(self):
        return self.httpd.server_address[1]

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()
