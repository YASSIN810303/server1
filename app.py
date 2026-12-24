import os
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

waiting = None
pairs = {}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_json({"status": "ok"})
        elif self.path.startswith("/status"):
            token = self.path.split("token=")[-1]
            peer = pairs.get(token)
            self.send_json({"peer": peer})
        else:
            self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        global waiting
        if self.path != "/join":
            self.send_json({"error": "not found"}, 404)
            return
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        address = body.get("address")
        token = secrets.token_hex(8)
        if waiting is None:
            waiting = (token, address)
            self.send_json({"token": token, "peer": None})
        else:
            other_token, other_address = waiting
            waiting = None
            pairs[token] = other_address
            pairs[other_token] = address
            self.send_json({"token": token, "peer": other_address})

    def send_json(self, data, code=200):
        payload = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        pass

port = int(os.environ.get("PORT", 10000))
ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()