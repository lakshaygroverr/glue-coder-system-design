# Episode 6 lab: a whole home network (router, laptop, phone) plus "the internet" (a website, a friend), inside ONE
# throwaway container. Each device is a Linux network namespace. Nothing touches your real network.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 iptables conntrack dnsmasq isc-dhcp-client \
    tcpdump curl python3 procps dnsutils whois iputils-ping ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /root/demo
COPY internet.sh be home.sh join.sh isp.sh count.py site.py ./
RUN chmod +x be && mv be /usr/local/bin/be
CMD ["bash", "-c", "source ./internet.sh && exec bash"]
