# join.sh: 7 new devices join a Wi-Fi whose router only has 6 addresses to give
for i in 1 2 3 4 5 6 7; do
  ip netns add dev$i
  ip -n router link add dev$i type veth peer name eth0 netns dev$i
  ip -n router link set dev$i master br0 up
  ip -n dev$i link set eth0 up
  ip netns exec dev$i timeout 6 dhclient -1 -lf /tmp/dev$i.leases -pf /tmp/dev$i.pid eth0 2>/dev/null
  echo "device $i got: $(ip -n dev$i -4 -o addr show eth0 | awk '{print $4}')"
done
