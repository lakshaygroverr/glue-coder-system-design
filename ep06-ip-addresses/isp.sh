# isp.sh: put this home behind the provider's own NAT (carrier-grade NAT), like many providers do
ip netns add isp                                  # the provider's big router
ip -n isp link add homes type bridge              # where its customers' homes connect
ip -n isp addr add 100.64.0.1/10 dev homes        # 100.64.0.0/10: the range reserved for this
ip -n isp link set homes up
ip -n inet link set p-router netns isp            # our home's cable now goes to the provider...
ip -n isp link set p-router master homes up
plug isp wan                                      # ...and the provider owns the public address
ip -n router addr flush dev wan
ip -n router addr add 100.64.0.7/10 dev wan       # our router gets a 100.64 address instead
ip -n router route add default via 100.64.0.1
ip -n isp addr add 203.0.113.7/24 dev wan
ip netns exec isp sysctl -qw net.ipv4.ip_forward=1
ip netns exec isp iptables -t nat -A POSTROUTING -o wan -j MASQUERADE
# a neighbour on the same provider
ip netns add neighbour
ip -n isp link add neighbour type veth peer name eth0 netns neighbour
ip -n isp link set neighbour master homes up
ip -n neighbour link set eth0 up
ip -n neighbour addr add 100.64.0.8/10 dev eth0
ip -n neighbour route add default via 100.64.0.1
# the website forgets which cable 203.0.113.7 used to be on (real networks announce a move like this by themselves)
ip -n website neigh flush all
echo "home moved behind the provider's NAT"
