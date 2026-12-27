"""
A scripted OpenAI-compatible endpoint for the instrument check only (no provider, no network): /v1/models,
/v1/chat/completions (with tool calls) and /v1/embeddings. When memory-editing tools are offered, it appends the newest
dated message line to memory once, then answers in plain text; otherwise it answers in plain text.

    python3 fake_openai.py --port 8399
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def line_of(messages):
    text = " ".join(str(m.get("content") or "") for m in messages if m.get("role") == "user")
    found = re.findall(r"\[\d{4}-\d{2}-\d{2}\][^\n\"\\]*", text)
    return found[-1] if found else ""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            self._send({"object": "list", "data": [{"id": "fake", "object": "model", "created": 0,
                                                     "owned_by": "fake", "context_length": 32000}]})
        else:
            self._send({"ok": True})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path.endswith("/embeddings"):
            inp = body.get("input")
            inp = [inp] if isinstance(inp, str) else inp
            dims = int(body.get("dimensions") or 1536)
            data = []
            for i, t in enumerate(inp):
                h = hashlib.sha256(str(t).encode()).digest()
                v = [(h[j % 32] / 255.0) - 0.5 for j in range(dims)]
                data.append({"object": "embedding", "index": i, "embedding": v})
            return self._send({"object": "list", "data": data, "model": "fake",
                               "usage": {"prompt_tokens": 1, "total_tokens": 1}})
        msgs = body.get("messages", [])
        tools = [t["function"]["name"] for t in body.get("tools", []) if t.get("type") == "function"]
        already = any(m.get("role") == "tool" for m in msgs[-3:])
        line = line_of(msgs)
        msg = {"role": "assistant", "content": "Noted."}
        mem_tool = next((t for t in ("core_memory_append", "memory_insert", "memory_append") if t in tools), None)
        if mem_tool and line and not already:
            args = {"label": "human", "content": line} if mem_tool == "core_memory_append" else \
                {"label": "human", "new_str": line, "insert_line": -1}
            msg = {"role": "assistant", "content": None,
                   "tool_calls": [{"id": f"call_{int(time.time() * 1e6)}", "type": "function",
                                   "function": {"name": mem_tool, "arguments": json.dumps(
                                       dict(args, request_heartbeat=False))}}]}
        elif "send_message" in tools:
            msg = {"role": "assistant", "content": None,
                   "tool_calls": [{"id": f"call_{int(time.time() * 1e6)}", "type": "function",
                                   "function": {"name": "send_message",
                                                "arguments": json.dumps({"message": "Noted."})}}]}
        self._send({"id": "x", "object": "chat.completion", "created": int(time.time()), "model": "fake",
                    "choices": [{"index": 0, "message": msg,
                                 "finish_reason": "tool_calls" if msg.get("tool_calls") else "stop"}],
                    "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8399)
    a = ap.parse_args()
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
