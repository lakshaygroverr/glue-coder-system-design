# internet.sh: builds "the internet" for the lab (runs automatically when the container starts).
#   a switch (namespace inet, bridge sw) with a website at 203.0.113.80 and a friend at 203.0.113.50.
# 203.0.113.0/24 and 2001:db8::/32 are ranges reserved for examples, so nothing here is a real address.
plug() { # plug NS IFNAME: a cable from namespace NS (its end is called IFNAME) into the internet switch
  ip -n inet link add p-$1 type veth peer name $2 netns $1; ip -n inet link set p-$1 master sw up; ip -n $1 link set $2 up; }
export -f plug
if ! ip netns list | grep -q '^inet'; then
  for n in inet website friend; do ip netns add $n; ip -n $n link set lo up; done
  ip -n inet link add sw type bridge; ip -n inet link set sw up
  plug website eth0; ip -n website addr add 203.0.113.80/24 dev eth0
  ip -n website addr add 2001:db8:ff::80/64 dev eth0; ip -n website -6 route add default via 2001:db8:ff::7
  plug friend eth0; ip -n friend addr add 203.0.113.50/24 dev eth0
  ip netns exec website python3 /root/demo/site.py > /root/demo/visitors.log 2>&1 &
  echo "internet ready: website 203.0.113.80, friend 203.0.113.50. Next: bash home.sh"
fi
