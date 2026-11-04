# Episode 5: DNS hands-on. Build your own DNS server, block a tracker, break it and fix it

Every command from the video, in order, with what each part does. All of it runs inside a throwaway Docker
container, so your real computer's DNS settings are never touched.

## Start the lab (once)
```
docker build -t dns-lab .
docker run -it --rm --hostname demo --dns 1.1.1.1 --cap-add NET_RAW --cap-add NET_ADMIN dns-lab
```
- `--dns 1.1.1.1`: the container asks Cloudflare's public resolver, not your internet provider's.
- `--cap-add NET_RAW --cap-add NET_ADMIN`: only needed for the sniffer in task 6.

To watch the website in a browser like in the video, add `-p 8080:80` and open `http://localhost:8080`.
(Inside the container the name `glue.test` works. Your real browser doesn't use the container's DNS.)

---

## Task 1: make a made-up name open your own website
```
echo '<h1>Hello from glue.test, served by my own DNS server</h1>' > index.html
python3 -m http.server 80 > server.log 2>&1 &
dig glue.test | grep status
curl http://glue.test
echo 'address=/glue.test/127.0.0.1' > my-dns.conf
echo 'server=1.1.1.1' >> my-dns.conf
dnsmasq --conf-file=my-dns.conf
dig glue.test @127.0.0.1 +short
echo 'nameserver 127.0.0.1' > /etc/resolv.conf
curl http://glue.test
```
| Command | What it does |
|---|---|
| `echo '...' > index.html` | Makes a one-line web page. `>` writes the text into a file. |
| `python3 -m http.server 80 ... &` | Starts a tiny web server on port 80. `&` runs it in the background. `> server.log 2>&1` sends its logs to a file. |
| `dig glue.test \| grep status` | `dig` asks DNS for a name. `grep status` keeps just the status line: `NXDOMAIN` means "this name doesn't exist". |
| `curl http://glue.test` | Fetches a URL from the terminal. It fails because nobody knows `glue.test`. |
| `address=/glue.test/127.0.0.1` | Our DNS rule: "anyone asking for glue.test, answer 127.0.0.1" (this machine). |
| `server=1.1.1.1` | For every other name, ask Cloudflare's resolver. |
| `dnsmasq --conf-file=my-dns.conf` | Starts our own DNS server with those rules (dnsmasq is the engine inside Pi-hole). |
| `dig glue.test @127.0.0.1 +short` | `@127.0.0.1` asks OUR server. `+short` prints just the answer. |
| `echo 'nameserver 127.0.0.1' > /etc/resolv.conf` | Tells this machine "use my DNS server for everything". |

## Task 2: create every record type yourself
```
echo 'host-record=glue.test,127.0.0.1,::1' > records.conf
echo 'cname=www.glue.test,glue.test' >> records.conf
echo 'mx-host=glue.test,mail.glue.test,10' >> records.conf
echo 'txt-record=glue.test,"v=spf1 -all"' >> records.conf
cat records.conf
dnsmasq --conf-file=records.conf
dig glue.test A +short @127.0.0.1
dig glue.test AAAA +short @127.0.0.1
dig www.glue.test +noall +answer @127.0.0.1
dig glue.test MX +short @127.0.0.1
dig glue.test TXT +short @127.0.0.1
```
| Record | What it means |
|---|---|
| A / AAAA (`host-record`) | Name to IPv4 address (`127.0.0.1`) and IPv6 address (`::1`). |
| CNAME | An alias: `www.glue.test` is just another name for `glue.test`. |
| MX | Where email for this domain goes. `10` is the priority (lower is tried first). |
| TXT (SPF) | A note other servers read. `v=spf1 -all` says "no server is allowed to send email as glue.test". |

`>>` adds a line to the file (one `>` would replace it). `+noall +answer` hides everything except the answer section.
If you're still running task 1's server, stop it first: `pkill dnsmasq`.

## Task 3: build a tiny tracker blocker (how Pi-hole works)
Run task 1 first (web server + our DNS server + `/etc/resolv.conf`). `tracker.html` is already in the folder.
```
cat tracker.html
curl -sI https://www.google-analytics.com/analytics.js | head -1
echo 'address=/google-analytics.com/0.0.0.0' >> my-dns.conf
pkill dnsmasq; sleep 1; dnsmasq --conf-file=my-dns.conf
dig www.google-analytics.com +short
curl -sI https://www.google-analytics.com/analytics.js | head -1
```
- `curl -sI ... | head -1`: `-I` asks only for the headers, `-s` hides the progress bar, `head -1` keeps the first line (`HTTP/2 200` = it loaded).
- `address=/google-analytics.com/0.0.0.0`: answer `0.0.0.0` (nowhere) for that domain and every name under it.
- `pkill dnsmasq; sleep 1; ...`: stop our DNS server, wait a second, start it again with the new rule.
- After the block, `dig` answers `0.0.0.0` and `curl` prints nothing: the tracker can't load.
In the video, the browser page goes from "Tracker: LOADED" to "Tracker: BLOCKED". (Browsers cache DNS answers
too, so restart the browser after changing the rule.)

## Task 4: watch "DNS propagation" happen (it's just caches expiring)
```
pkill dnsmasq
echo 'host-record=shop.test,192.0.2.10' > owner.conf
echo 'local-ttl=60' >> owner.conf
dnsmasq -C owner.conf --listen-address=127.0.0.2 --bind-interfaces
dnsmasq -C /dev/null --no-resolv --server=127.0.0.2 --listen-address=127.0.0.1 --bind-interfaces
echo 'nameserver 127.0.0.1' > /etc/resolv.conf
dig shop.test +noall +answer
sed -i 's/192.0.2.10/192.0.2.20/' owner.conf
pkill -f owner.conf; sleep 1; dnsmasq -C owner.conf --listen-address=127.0.0.2 --bind-interfaces
dig shop.test +noall +answer @127.0.0.2
watch -n 1 dig shop.test +noall +answer
```
- Two DNS servers: the **owner's** server on `127.0.0.2` (it holds the real record) and a **resolver** on `127.0.0.1`
  (like your internet provider's: it asks the owner and remembers the answer).
- `local-ttl=60`: the owner says "you may remember this answer for 60 seconds" (the TTL).
- `sed -i 's/old/new/' owner.conf`: the owner changes the IP. Asking the owner directly shows the new IP at once.
- `watch -n 1 ...` re-runs the command every second. The resolver keeps giving the OLD IP while the TTL counts
  down, then switches. That's all "propagation" is. Press Ctrl+C to stop.
- `192.0.2.x` is a range reserved for examples, so it never points at anyone's real server.

## Task 5: break it, then fix it
Run task 1 first.
```
curl http://glue.test
pkill dnsmasq
curl http://glue.test
curl http://127.0.0.1
dnsmasq --conf-file=my-dns.conf
curl http://glue.test
```
With the DNS server stopped, the name fails, but `curl http://127.0.0.1` still gets the page: the website never
went down, only the phone book did. That's why engineers joke "it's always DNS".

## Task 6: who can see your DNS questions, and how to hide them
Open two terminals into the same container (`docker exec -it <container> bash` for the second one).
```
# terminal 1: the "spy"
tcpdump -i any -n -l port 53
# terminal 2: you
dig wikipedia.org @1.1.1.1 +short
curl -s https://example.com > /dev/null
curl -s --doh-url https://1.1.1.1/dns-query -o /dev/null -w '%{http_code}\n' https://wikipedia.org
```
- `tcpdump -i any -n -l port 53`: shows every packet on port 53 (plain DNS). `-n` = don't look up names, `-l` = print right away.
- The first two commands show up in the sniffer in plain text: `A? wikipedia.org`, `A? example.com`.
- `--doh-url` makes curl ask DNS **inside HTTPS** (DNS over HTTPS). Nothing appears on port 53, so the spy sees nothing.

## Privacy
Everything runs inside the container, and the sniffer only sees the container's own traffic.
Don't sniff networks you don't own.
