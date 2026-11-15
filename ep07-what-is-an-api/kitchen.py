# Our own API: a menu, an API key and a rate limit. Standard library only.
#   python3 kitchen.py        then: curl -H "X-API-Key: demo-key-123" localhost:8000/v1/menu
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

MENU = [{"dish": "Masala dosa", "price": 8}, {"dish": "Poutine", "price": 9}, {"dish": "Tacos", "price": 7}]
KEY = "demo-key-123"      # FAKE key, made up for this demo. Real keys go in env vars, never in code.
LIMIT, WINDOW = 5, 10     # 5 orders every 10 seconds
hits = []                 # ponytail: one shared limit for everyone; real APIs count per key

class Waiter(BaseHTTPRequestHandler):
    def do_GET(self):
        global hits
        now = time.time()
        hits = [t for t in hits if now - t < WINDOW]
        if self.headers.get("X-API-Key") != KEY:
            return self.reply(401, {"error": "missing or wrong API key"})
        if len(hits) >= LIMIT:
            return self.reply(429, {"error": "too many requests, slow down"}, {"Retry-After": str(WINDOW)})
        hits.append(now)
        if self.path == "/v1/menu":
            return self.reply(200, MENU)
        self.reply(404, {"error": "that's not on the menu"})

    def reply(self, code, body, headers={}):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write((json.dumps(body) + "\n").encode())

    def log_message(self, *a): pass

if __name__ == "__main__":
    print("Kitchen open on http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), Waiter).serve_forever()
