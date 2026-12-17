"""What an automated scan sees on a small site with one mistake. Runs only on your own machine (127.0.0.1).

Canada's Cyber Centre (Nov 2026): threat actors "increasingly using automated and AI-enabled tools
to identify and attack internet-facing systems". This demo shows the boring part those tools automate:
asking a site for ~100 well-known paths and reading what comes back.

  python demo.py          # BAD site, then the FIXED site, same scan
  PAUSE=2 python demo.py  # hold each section on screen (used for the recording)
"""
import os, sys, time, threading, http.server, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

PAUSE = float(os.environ.get("PAUSE", "0"))
G, R, Y, D, B, X = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[2m", "\033[1m", "\033[0m"

# Fake secrets. Nothing here is real.
ENV = b"DB_PASSWORD=hunter2-demo\nSTRIPE_KEY=sk_live_DEMO_NOT_REAL\nADMIN_EMAIL=owner@example.com\n"
GITCFG = b'[remote "origin"]\n\turl = https://github.com/example/shop.git\n'

def make_handler(fixed):
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def send(self, code, body, ctype="text/plain"):
            self.send_response(code); self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            p = self.path.split("?")[0]
            if p == "/": return self.send(200, b"<h1>Maple Mugs</h1>", "text/html")
            if not fixed:
                if p == "/.env": return self.send(200, ENV)                     # mistake 1: secrets file deployed
                if p == "/.git/config": return self.send(200, GITCFG)           # mistake 2: .git folder deployed
                if p == "/api/order":                                           # mistake 3: debug errors on
                    return self.send(500, b'Traceback (most recent call last):\n  File "/srv/shop/app.py", line 42\n'
                                          b"psycopg2.OperationalError: login failed: shop_admin\n")
            if p == "/api/order": return self.send(500, b"Something went wrong.")
            return self.send(404, b"Not found")
    return H

PATHS = """.env .env.local .env.bak .git/config .git/HEAD .svn/entries .DS_Store config.json config.yml
config.php wp-config.php wp-config.php.bak wp-login.php wp-admin/ xmlrpc.php phpinfo.php info.php
admin/ administrator/ login/ dashboard/ phpmyadmin/ pma/ server-status actuator/env actuator/health
backup.zip backup.sql db.sql dump.sql site.tar.gz .aws/credentials .ssh/id_rsa id_rsa .npmrc
.htaccess .htpasswd web.config docker-compose.yml Dockerfile package.json composer.json
api/ api/order api/users api/v1/users graphql swagger.json openapi.json debug/ test/ old/ tmp/
logs/ error.log access.log robots.txt sitemap.xml crossdomain.xml .well-known/security.txt
cgi-bin/ shell.php upload/ uploads/ files/ storage/ vendor/ node_modules/ .vscode/settings.json
.idea/workspace.xml Thumbs.db README.md CHANGELOG.md LICENSE install.php setup.php console/
jenkins/ .gitlab-ci.yml .travis.yml env.js config.js settings.py local_settings.py secrets.json
credentials.json token.txt keys.txt private.key server.key""".split()

def fetch(base, p):
    try:
        with urllib.request.urlopen(base + "/" + p, timeout=3) as r: return p, r.status, r.read()
    except urllib.error.HTTPError as e: return p, e.code, e.read()

def scan(base):
    t = time.perf_counter()
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda p: fetch(base, p), PATHS))
    ms = (time.perf_counter() - t) * 1000
    hits = [(p, c, b) for p, c, b in res if c == 200 or (c >= 500 and b"Traceback" in b)]
    return ms, hits

def pause(): time.sleep(PAUSE)

def run(fixed, port):
    http.server.ThreadingHTTPServer.request_queue_size = 128  # default 5 drops parallel connects (1 s SYN retry)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), make_handler(fixed))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    label = f"{G}FIXED site{X}" if fixed else f"{R}site with 3 mistakes{X}"
    print(f"\n{B}Scanning {label}{B} ({len(PATHS)} common paths){X}"); time.sleep(0.4)
    ms, hits = scan(base)
    print(f"{D}{len(PATHS)} requests in {ms:.0f} ms{X}"); pause()
    if not hits: print(f"{G}0 secrets found.{X}")
    for p, c, body in hits:
        print(f"\n{R}FOUND{X} /{p}  {D}(HTTP {c}){X}")
        for line in body.decode().strip().splitlines()[:3]: print(f"  {Y}{line}{X}")
        pause()
    srv.shutdown(); pause()
    return ms, hits

if __name__ == "__main__":
    ms1, h1 = run(False, 8081)
    ms2, h2 = run(True, 8082)
    print(f"\n{B}Same scan. Before: {len(h1)} leaks in {ms1:.0f} ms. After: {len(h2)}.{X}")
    sys.exit(0)
