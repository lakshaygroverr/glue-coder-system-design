# Episode 6: IP addresses hands-on. Build a home network, break it, fix it with NAT, run out of addresses

Every command from the video, in order, with what each part does. Everything runs inside ONE throwaway Docker container:
the router, the laptop, the phone, the website and the friend are all Linux network namespaces (separate network
stacks, the same thing Docker uses under the hood). Nothing touches your real network.

All "public" addresses are from ranges reserved for examples (`203.0.113.0/24`, `2001:db8::/32`), so they're safe to
show and they never leave the container. Only task 6 (`dig AAAA google.com`) and task 7 (`whois 8.8.8.8`) use the real internet.

## Start the lab (once)
```
docker build -t ip-lab .
docker run -it --rm --privileged --name ip-lab --dns 1.1.1.1 ip-lab
```
- `--privileged`: needed to create network namespaces, bridges and firewall rules inside the container.
- `--dns 1.1.1.1`: the container asks Cloudflare's public resolver, not your internet provider's.

The website (`203.0.113.80`) and a friend (`203.0.113.50`) start automatically. Then:
```
bash home.sh
```
**To be a device**, open another terminal and run `docker exec -it ip-lab be laptop` (or `phone`, `router`, `website`,
`friend`, `neighbour`). The prompt shows which machine you are, just like in the video.

Your addresses will differ from the video (DHCP picks them). Use `hostname -I` on a device to see its own.

---

## Task 1: build a home network; devices ASK the router for an address (DHCP)
```
cat home.sh
bash home.sh
```
| Line in home.sh | What it does |
|---|---|
| `ip netns add router` | Makes a new, empty machine (a network namespace) called router. Same for laptop and phone. |
| `ip -n router link add br0 type bridge` | A switch inside the router: the part of a Wi-Fi box that connects devices together. |
| `ip -n router addr add 192.168.1.1/24 dev br0` | The router's own address. `/24`: the first three numbers name the network, the last names the device. |
| `ip -n router link add $d type veth peer name eth0 netns $d` | A virtual cable from the switch to the device. No address yet! |
| `plug router wan` + `addr add 203.0.113.7/24 dev wan` | Plugs the router into "the internet" with its one public address. |
| `sysctl -qw net.ipv4.ip_forward=1` | Makes it a router: it passes packets along instead of ignoring them. |

**router:**
```
dnsmasq -d --port=0 --interface=br0 --dhcp-range=192.168.1.10,192.168.1.50,12h
```
`dnsmasq` is a small DHCP + DNS server found in many home routers. `-d` stays in the foreground and logs every step.
`--port=0` turns off its DNS part. `--dhcp-range=` hands out `.10` to `.50`, each for 12 hours.

**laptop:**
```
ip -4 addr show eth0      # no address yet
dhclient -v eth0          # ask: DISCOVER, OFFER, REQUEST, ACK
ip -4 addr show eth0      # now it has one, with a lease (valid_lft) counting down
ip route                  # "default via 192.168.1.1": the default gateway
```
**phone:** `dhclient -v eth0`, then `hostname -I`.

## Task 2: give it internet. It fails, then NAT fixes it
**website:** `tcpdump -n -i eth0 tcp port 80` (shows every web packet arriving; `-n` = numbers, not names)

**laptop:** `curl --max-time 5 203.0.113.80` times out. The website DID get the packets, from `192.168.1.x`, a
private address it can't answer. On the real internet, nobody routes private addresses.

**router:**
```
iptables -t nat -A POSTROUTING -o wan -j MASQUERADE
```
| Part | Meaning |
|---|---|
| `-t nat` | The address-changing table of the Linux firewall. |
| `-A POSTROUTING` | Add a rule for packets that are about to leave. |
| `-o wan` | ...leaving through the internet side. |
| `-j MASQUERADE` | Swap the "from" address for the router's own public address. This is NAT. |

**laptop / phone:** `curl 203.0.113.80` now answers "Hi! I see you as 203.0.113.7" for both.

**router:** `conntrack -L -p tcp`: the router's notebook. One line per connection: which device, which port, so replies
go back to the right one.

## Task 3: host a site from home (port forwarding)
**laptop:**
```
echo 'Hello from my home server!' > index.html
python3 -m http.server 8000 --bind 0.0.0.0
```
**friend:** `curl --max-time 5 203.0.113.7:8000` fails (the router doesn't know which device should get it), and
`curl --max-time 5 192.168.1.x:8000` fails too (a private address doesn't exist from outside).

**router** (put your laptop's address in place of `192.168.1.x`):
```
iptables -t nat -A PREROUTING -i wan -p tcp --dport 8000 -j DNAT --to-destination 192.168.1.x:8000
```
`PREROUTING` = as soon as a packet arrives. `-i wan -p tcp --dport 8000` = coming in from the internet, TCP, port 8000.
`DNAT` (destination NAT) rewrites the "to" address to the laptop. This is your router's "port forwarding" page.

**friend:** `curl 203.0.113.7:8000` now works, and the laptop's log shows the friend's real address.
Only forward ports you really need: each one is a door into your home.

## Task 4: localhost vs 0.0.0.0, and "address already in use"
**laptop:**
```
echo 'Hello from port 3000' > index.html
python3 -m http.server 3000 --bind 127.0.0.1 &> server.log &
curl localhost:3000                  # works: 127.0.0.1 always means "this same machine"
```
**phone:** `curl 192.168.1.x:3000` fails: the server only listens on the laptop's loopback.

**laptop:**
```
ss -tln                              # listening ports: 127.0.0.1:3000 (t = TCP, l = listening, n = numbers)
kill %1                              # stop that background job
python3 -m http.server 3000 --bind 0.0.0.0 &> server.log &   # 0.0.0.0 = every address this machine has
```
**phone:** `curl 192.168.1.x:3000` now works.

**laptop:** start a second server on the same port and hit the real error, then fix it:
```
python3 -m http.server 3000          # OSError: [Errno 98] Address already in use
ss -tlnp | grep 3000                 # p = show the process that owns it
kill <pid>
python3 -m http.server 3000          # serving
```

## Task 5: run out of addresses, for real
Stop the first `dnsmasq` (Ctrl+C in the router window), then on the **router**:
```
dnsmasq -d --port=0 --interface=br0 --dhcp-range=192.168.1.100,192.168.1.105,12h --dhcp-leasefile=/tmp/pool6.leases
```
Six addresses. In the main window:
```
cat join.sh
bash join.sh          # devices 1-6 get an address, device 7 gets nothing ("no address available")
python3 count.py      # /29 = 8, /24 = 256, /16 = 65536, all of IPv4 = 4294967296
```

## Task 6: add IPv6. Every device gets its own address, no NAT
First give the router its IPv6 uplink (we did this off camera):
```
ip -n router addr add 2001:db8:ff::7/64 dev wan
ip netns exec router sysctl -qw net.ipv6.conf.all.forwarding=1
```
Stop dnsmasq again, then on the **router**:
```
ip addr add 2001:db8:1::1/64 dev br0
dnsmasq -d --port=0 --interface=br0 --enable-ra --ra-param=br0,5 --dhcp-range=::,constructor:br0,ra-only
```
`--enable-ra` sends router advertisements ("this home's network is 2001:db8:1::/64"), every 5 seconds. Devices build
their own address from it (SLAAC).

**laptop / phone:** `ip -6 addr show eth0 scope global`. **laptop:** `ping -c 3 <phone's address>`, then
`curl 'http://[2001:db8:ff::80]'`: the website sees the laptop's OWN address. No NAT.

Main window (real internet):
```
dig AAAA google.com +short
python3 -c 'print(2**128)'
python3 -c 'print(2**128 // 2**32)'
```

## Task 7: what does an IP reveal? And the provider's own NAT (CGNAT)
```
whois 8.8.8.8 | grep -E '^(OrgName|City|StateProv|Country)'
cat isp.sh
bash isp.sh
```
`whois` shows who owns an address block (for a home connection: your internet provider), not where a person lives.
`isp.sh` puts the home behind the provider's NAT: our router now gets `100.64.0.7` (`100.64.0.0/10` is reserved for this,
RFC 6598), and the provider keeps the public `203.0.113.7`.

**router:** `ip -4 addr show wan` shows 100.64.0.7. **laptop** and **neighbour:** `curl 203.0.113.80`: both are seen
as 203.0.113.7. Two homes, one public address.

---
Homework: open your router's admin page. Find the DHCP range, the list of connected devices, and the internet-side
address. Does it start with 100.64? Tell me in the comments.
