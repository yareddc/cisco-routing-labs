# Lab 02 · Static routing and IP SLA

## 1. Track the default route with IP SLA

**Task:** R4 should remove its static default route if ISP1 (198.51.100.2)
becomes unreachable.

```
R4# show ip route 0.0.0.0
R4# show running-config | include ip route

R4(config)# ip sla 1
R4(config-ip-sla)# icmp-echo 198.51.100.2
R4(config-ip-sla-echo)# timeout 5000
R4(config)# ip sla schedule 1 life forever start-time now
R4(config)# track 1 ip sla 1 reachability

R4(config)# no ip route 0.0.0.0 0.0.0.0 198.51.100.2
R4(config)# ip route 0.0.0.0 0.0.0.0 198.51.100.2 track 1
```

A plain static route stays in the routing table as long as its exit interface
is up, even if the ISP behind it is down. Tying the route to a tracked IP SLA
probe means the route is withdrawn as soon as the probe fails. The timeout is
in milliseconds.

**Verify**

```
show ip sla statistics 1
show track 1
show ip route 0.0.0.0
```

## 2. Backup path with a floating static route

**Task:** Add a backup default route on R4 through R1 (10.0.14.1), with an
administrative distance of 4.

```
R4(config)# ip route 0.0.0.0 0.0.0.0 10.0.14.1 4
```

The tracked primary route has AD 1, so it wins while ISP1 is reachable. When
track 1 goes down and the primary is withdrawn, the AD 4 route "floats" into
the routing table.

**Verify:** shut the ISP1 link (or block the probe), then check `show track 1`
and `show ip route 0.0.0.0`. The next hop should change to 10.0.14.1.

## 3. Interface and next hop in one static route

**Task:** On R5, route 8.0.0.0/8 using exit interface e0/0 and next hop
10.0.56.6, adjusting it if needed so that 8.8.8.8 is reachable. Don't consult
the diagram.

```
R5(config)# ip route 8.0.0.0 255.0.0.0 Ethernet0/0 10.0.56.6
R5# ping 8.8.8.8
R5# show ip route 8.8.8.8
```

A fully specified route is only usable if the next hop answers ARP on that
interface. In this lab the ping failed with the route above, so the fix was to
use the exit interface alone:

```
R5(config)# no ip route 8.0.0.0 255.0.0.0 Ethernet0/0 10.0.56.6
R5(config)# ip route 8.0.0.0 255.0.0.0 Ethernet0/0
```

With only an Ethernet exit interface, R5 ARPs for every destination and relies
on the neighbor answering with proxy ARP. That works, but it fills the ARP
cache, so in production prefer a correct next-hop address.
