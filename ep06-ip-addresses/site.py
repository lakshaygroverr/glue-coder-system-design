# The lab's website: answers with the address it sees you coming from (IPv4 and IPv6), logs every visitor.
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer
class S(HTTPServer): address_family = socket.AF_INET6
class H(BaseHTTPRequestHandler):
    def ip(s): return s.client_address[0].removeprefix("::ffff:")
    def do_GET(s):
        b = f"Hi! I see you as {s.ip()}\n".encode(); s.send_response(200); s.end_headers(); s.wfile.write(b)
    def log_message(s, *a): print(f"visitor from {s.ip()}", flush=True)
S(("::", 80), H).serve_forever()
