import ipaddress
for net in ["192.168.1.0/29", "192.168.1.0/24", "192.168.0.0/16", "0.0.0.0/0"]:
    print(net, "=", ipaddress.ip_network(net).num_addresses, "addresses")
