# Episode 5 lab: a throwaway Linux box with everything from the video (your own DNS server, dig, curl, a sniffer).
# Nothing here touches your real computer's DNS settings.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends dnsmasq dnsutils curl python3 procps tcpdump ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /root/demo
COPY tracker.html .
CMD ["bash"]
