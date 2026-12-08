# Two identical shops, one difference: who decides the price. Standard library only, no real money anywhere.
#   python3 shop.py     then open http://127.0.0.1:7200/shop1 and http://127.0.0.1:7200/shop2
# The FRONTEND (the page + its JavaScript) is the same for both. It reads the price from the page and sends it.
#   /shop1 backend TRUSTS the price the browser sent.          -> edit the price in DevTools, you pay 1 cent.
#   /shop2 backend looks the price up in its OWN catalog.       -> the edited price is rejected.
#   /weather  a page with an API key pasted into its JavaScript   -> View Source (Ctrl+U) shows the key to anyone.
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

CATALOG = {"headphones": 149.99}  # lives on the server: the browser never gets to edit this

PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Shop %(n)s</title><link rel=icon href="data:,">
<style>body{font:18px system-ui;background:#f4f1ea;color:#1b1b1b;margin:0;padding:22px;text-align:center}
.tag{display:inline-block;background:#1b1b1b;color:#fff;border-radius:99px;padding:4px 14px;font-weight:700;font-size:15px}
.card{background:#fff;border-radius:18px;padding:18px;margin-top:14px;box-shadow:0 6px 20px rgba(0,0,0,.08)}
.pic{font-size:84px;line-height:1.1}h1{font-size:24px;margin:6px 0}#price{font-size:40px;font-weight:800;color:#d9480f}
button{font:800 22px system-ui;padding:14px 0;width:100%%;border:0;border-radius:12px;background:#ffd43b;margin-top:12px}
#result:empty{display:none}#result{position:fixed;left:0;right:0;top:0;padding:18px 12px;font-size:23px;font-weight:800;color:#fff;box-shadow:0 6px 18px rgba(0,0,0,.25)}.ok{background:#2b8a3e}.no{background:#c92a2a}</style>
<span class=tag>SHOP %(n)s</span>
<div class=card><div class=pic>&#127911;</div><h1>Studio headphones</h1>
<div>Price: <span id="price">$149.99</span></div>
<button onclick="buy()">Buy now</button><div id=result></div></div>
<script>
async function buy() {
  const price = parseFloat(document.getElementById('price').textContent.replace('$', ''));
  const r = await fetch('/api/%(api)s/checkout', {method: 'POST', body: JSON.stringify({item: 'headphones', price})});
  const d = await r.json();
  const el = document.getElementById('result');
  el.className = r.ok ? 'ok' : 'no';
  el.textContent = r.ok ? '✅ Order confirmed! Charged $' + d.charged.toFixed(2) : '❌ Order rejected: ' + d.error;
}
</script>"""


# The MISTAKE: a secret inside frontend code. The key is fake, but a real one would leak exactly like this.
WEATHER = """<!doctype html><meta charset=utf-8><title>Glue Weather</title><link rel=icon href="data:,">
<style>body{font:22px system-ui;background:#e7f5ff;text-align:center;padding:40px}#w{font-size:64px;margin:20px}</style>
<h1>Glue Weather</h1><div id=w>&#9925;</div><p>Demo page: no real weather here</p>
<script>
// frontend code: this whole file is downloaded by every visitor
const API_KEY = "sk_live_FAKE_glue_coder_0000";
async function load() {
  // a real app would call the weather company here, sending API_KEY with every request
}
load();
</script>"""


class Shop(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/weather":
            return self.reply(200, "text/html; charset=utf-8", WEATHER.encode())
        n = {"/shop1": "1", "/shop2": "2"}.get(self.path)
        if not n:
            return self.reply(404, "text/plain", b"try /shop1 or /shop2")
        self.reply(200, "text/html; charset=utf-8", (PAGE % {"n": n, "api": "shop" + n}).encode())

    def do_POST(self):
        order = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        sent, real = order.get("price"), CATALOG.get(order.get("item"))
        if real is None or not isinstance(sent, (int, float)):
            return self.send_json(400, {"error": "bad order"})
        if self.path == "/api/shop1/checkout":  # BAD: charges whatever the browser says
            return self.send_json(200, {"charged": sent})
        if self.path == "/api/shop2/checkout":  # GOOD: the server decides the price
            if sent != real:
                return self.send_json(400, {"error": f"price changed. The real price is ${real:.2f}"})
            return self.send_json(200, {"charged": real})
        self.send_json(404, {"error": "not found"})

    def send_json(self, code, obj):
        self.reply(code, "application/json", json.dumps(obj).encode())

    def reply(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 7200), Shop).serve_forever()
