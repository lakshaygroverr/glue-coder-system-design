"""Why patching alone isn't enough: a stolen signing key keeps working until you ROTATE it. Runs locally, nothing leaves this PC.

ASP.NET signs login cookies with a "machine key". NemesIIS attackers stole those keys (Sophos, Dec 2026),
and "Patching does not change ASP.NET machine keys." This is the same idea with a tiny HMAC-signed cookie:

  python keys.py          # forge an admin cookie with a stolen key: before patch, after patch, after key rotation
  PAUSE=2 python keys.py  # hold each step on screen (used for the recording)
"""
import hmac, hashlib, os, secrets, time

PAUSE = float(os.environ.get("PAUSE", "0"))
G, R, Y, D, B, X = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[2m", "\033[1m", "\033[0m"

class Site:
    def __init__(self): self.key = secrets.token_bytes(32); self.patched = False
    def sign(self, user, key=None): return f"{user}.{hmac.new(key or self.key, user.encode(), hashlib.sha256).hexdigest()[:16]}"
    def login(self, cookie):  # the server trusts any cookie its key signed
        user, sig = cookie.rsplit(".", 1)
        return user if hmac.compare_digest(sig, self.sign(user).rsplit(".", 1)[1]) else None

def step(title, site, cookie):
    print(f"\n{B}{title}{X}"); time.sleep(PAUSE / 3)
    who = site.login(cookie)
    print(f"  forged cookie -> {G + 'REJECTED' + X if not who else R + 'LOGGED IN AS ' + who.upper() + X}")
    time.sleep(PAUSE)

site = Site()
print(f"\n{B}1) Attacker uses the bug and steals the signing key{X}")
stolen = site.key
print(f"  {Y}stolen key: {stolen.hex()[:24]}...{X}"); time.sleep(PAUSE)
forged = site.sign("admin", key=stolen)
print(f"  {Y}forged cookie: {forged}{X}\n  {D}(made on the attacker's own PC){X}"); time.sleep(PAUSE)

step("2) Before the patch", site, forged)
site.patched = True
step(f"3) After the patch {D}(bug fixed, same key){X}", site, forged)
site.key = secrets.token_bytes(32)
step(f"4) After ROTATING the key {D}(new machine key){X}", site, forged)
print(f"\n{B}Patch = bug fixed. New key = new locks.{X}")
