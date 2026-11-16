# A PRETEND "Sign in with Google", in the browser. Two tiny websites on this computer only:
#   the app ("Glue Weather")  http://localhost:7000      the pretend Google  http://localhost:9000
# You type your password on the "Google" page only. Google hands the app a token (a ticket); the app uses the ticket
# to ask Google's API "who is this?" and gets name + email. The app never sees the password.
# Real Google does this with OAuth, plus much more security. Standard library only.
#   python3 signin.py      then open http://localhost:7000
import html, json, secrets, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse, quote

USER = {"name": "Glue Coder", "email": "gluecoder@example.com", "password": "hunter2"}   # fake demo user
tokens = set()
CSS = """<style>body{font:22px system-ui,sans-serif;margin:0;min-height:100vh;display:grid;place-items:center;background:%s}
.card{background:#fff;border-radius:18px;padding:48px 56px;width:560px;box-shadow:0 10px 40px #0002}
h1{margin:0 0 10px;font-size:40px}.muted{color:#666}input{font:22px system-ui;width:100%%;box-sizing:border-box;padding:14px;
border:2px solid #ccc;border-radius:10px;margin:14px 0}button,.btn{font:bold 22px system-ui;padding:16px 26px;border-radius:12px;
border:0;cursor:pointer;text-decoration:none;display:inline-block}pre{background:#0d1117;color:#e6edf3;padding:18px;border-radius:10px;
font-size:20px;white-space:pre-wrap}.ok{color:#188038;font-weight:bold}</style>"""

def page(h, bg, body):
    h.send_response(200); h.send_header("Content-Type", "text/html; charset=utf-8"); h.end_headers()
    h.wfile.write(f"<!doctype html><meta charset=utf-8>{CSS % bg}<div class=card>{body}</div>".encode())

class Google(BaseHTTPRequestHandler):      # the pretend Google: a sign-in page + an API
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/signin":            # the sign-in page, on Google's own address
            back = html.escape(parse_qs(u.query).get("redirect", [""])[0])
            return page(self, "#e8f0fe", f"""<p class=muted>Pretend Google &middot; localhost:9000</p><h1>Sign in</h1>
              <p>to continue to <b>Glue Weather</b></p><p>&#128100; {USER['name']} &middot; {USER['email']}</p>
              <form method=post action=/signin><input type=hidden name=redirect value="{back}">
              <input type=password name=password placeholder="Password" autofocus>
              <button style="background:#1a73e8;color:#fff">Next</button></form>""")
        if u.path == "/me":                # the API: who is this user? Only with a valid ticket
            token = self.headers.get("Authorization", "").removeprefix("Bearer ")
            if token not in tokens: return self.json(401, {"error": "no valid token"})
            return self.json(200, {"name": USER["name"], "email": USER["email"]})
        self.json(404, {"error": "not found"})

    def do_POST(self):                     # only Google ever sees the password
        form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        if form.get("password") != [USER["password"]]: return self.json(401, {"error": "wrong password"})
        token = "tok_" + secrets.token_hex(8); tokens.add(token)
        self.send_response(302); self.send_header("Location", form["redirect"][0] + "?token=" + token); self.end_headers()

    def json(self, code, body):
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write((json.dumps(body) + "\n").encode())

    def log_message(self, *a): pass

class App(BaseHTTPRequestHandler):         # the app: it never asks for your password
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/callback":          # Google sent you back with a ticket; the app calls Google's API with it
            token = parse_qs(u.query).get("token", [""])[0]
            req = urllib.request.Request("http://127.0.0.1:9000/me", headers={"Authorization": "Bearer " + token})
            me = json.load(urllib.request.urlopen(req))
            return page(self, "#fff4e0", f"""<h1>&#9925; Hi, {html.escape(me['name'])}!</h1>
              <p>The app got a ticket: <code>{html.escape(token)}</code></p><p>It asked Google's API who you are. Google answered:</p>
              <pre>{html.escape(json.dumps(me, indent=2))}</pre><p class=ok>&#10003; Your password: never sent to this app</p>""")
        back = quote("http://localhost:7000/callback", safe="")
        page(self, "#fff4e0", f"""<h1>&#9925; Glue Weather</h1><p class=muted>An app that wants to know who you are.</p>
          <p><a class=btn style="background:#fff;border:2px solid #ccc;color:#333" href="http://localhost:9000/signin?redirect={back}">
          G&nbsp;&nbsp;Sign in with Google</a></p>""")

    def log_message(self, *a): pass

threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", 9000), Google).serve_forever, daemon=True).start()
print("Pretend Google on http://localhost:9000 | Glue Weather app on http://localhost:7000")
ThreadingHTTPServer(("127.0.0.1", 7000), App).serve_forever()
