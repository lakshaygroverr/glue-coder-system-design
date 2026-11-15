# A PRETEND "Google" sign-in, to show the idea behind "Sign in with Google" (real Google uses OAuth; same idea).
# You give your password to Google only. Google gives back a token (a ticket). The app uses the ticket, never the password.
#   python3 google.py        then: POST /login with password=...  ->  token     GET /me with "Authorization: Bearer <token>"
import json, secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

USER = {"name": "Alex", "email": "alex@example.com", "password": "hunter2"}   # fake demo user
tokens = set()

class Google(BaseHTTPRequestHandler):
    def do_POST(self):   # the "Google sign-in page": only Google ever sees the password
        form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        if form.get("password") != [USER["password"]]:
            return self.reply(401, "wrong password\n")
        token = "tok_" + secrets.token_hex(8)
        tokens.add(token)
        self.reply(200, token + "\n")

    def do_GET(self):    # what the app is allowed to ask for, with the ticket
        token = self.headers.get("Authorization", "").removeprefix("Bearer ")
        if token not in tokens:
            return self.reply(401, json.dumps({"error": "no valid token"}) + "\n")
        self.reply(200, json.dumps({"name": USER["name"], "email": USER["email"]}) + "\n")

    def reply(self, code, text):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", 9000), Google).serve_forever()
