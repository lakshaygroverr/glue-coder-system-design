# Pretend car shop checkout: shows why refreshing after a POST is dangerous. Standard library only.
#   python3 shop.py      then open http://127.0.0.1:7100, click Buy, then press F5 (refresh)
from http.server import BaseHTTPRequestHandler, HTTPServer

orders = 0

PAGE = """<!doctype html><meta charset=utf-8><title>Glue City Motors</title>
<style>body{font:22px system-ui;background:#1a0b2e;color:#fff;text-align:center;padding:60px}
h1{color:#ff4fd8}button{font:bold 26px system-ui;padding:18px 48px;border:0;border-radius:12px;background:#ffb84f}
.o{font-size:56px;color:#5ff2ff}</style><h1>Glue City Motors</h1>%s"""

class Shop(BaseHTTPRequestHandler):
    def do_GET(self):
        self.reply(PAGE % '<p>Neon Coupe . $45,000</p><form method=post action=/checkout><button>Buy now</button></form>')

    def do_POST(self):
        global orders
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        orders += 1
        charged = orders * 45000
        self.reply(PAGE % f'<p>Order placed!</p><p class=o>Order #{orders}</p><p>Total charged so far: ${charged:,}</p>')

    def reply(self, html):
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("127.0.0.1", 7100), Shop).serve_forever()
