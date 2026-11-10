# home.sh: a home network, built from scratch
ip netns add router                      # the Wi-Fi router
ip netns add laptop                      # and two devices
ip netns add phone
# inside the router: a switch (the "Wi-Fi") with the router's own address on it, 192.168.1.1
ip -n router link add br0 type bridge
ip -n router addr add 192.168.1.1/24 dev br0
ip -n router link set br0 up
# connect each device to it with a virtual cable (no address yet!)
for d in laptop phone; do
  ip -n router link add $d type veth peer name eth0 netns $d
  ip -n router link set $d master br0 up
  ip -n $d link set eth0 up; ip -n $d link set lo up
done
# plug the router into the internet: its one public address
plug router wan
ip -n router addr add 203.0.113.7/24 dev wan
ip netns exec router sysctl -qw net.ipv4.ip_forward=1   # routers pass packets along
echo "built: router, laptop, phone"
