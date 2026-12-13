# Lab 03 · Policy-based routing

PBR overrides the routing table for matching packets. It is applied with
`ip policy route-map` on the interface where packets **arrive**, and it only
affects transit traffic. Use `ip local policy route-map` for traffic the router
itself originates.

## 1. Set the next hop for traffic from a neighbor

**Task:** R1's loopback (1.1.1.1) currently reaches 5.5.5.5 through
ISP1 → R4 → R3 → R6 → R5. Make R3 forward all traffic arriving from R4 to R2
instead.

```
R3# show ip interface brief

R3(config)# route-map RM_GOTOR2 permit 10
R3(config-route-map)# set ip next-hop 10.0.23.2

R3(config)# interface Serial2/0.304
R3(config-subif)# ip policy route-map RM_GOTOR2
```

Serial2/0.304 is R3's link from R4 (the incoming interface). A route-map entry
without a `match` clause matches all traffic. On a point-to-point link,
`set interface Serial2/0.302` would also work in place of the next hop.

**Verify**

```
show ip policy
show route-map RM_GOTOR2
R1# traceroute 5.5.5.5 source 1.1.1.1
```

## 2. Source-based routing

**Task:** On R7, create and advertise loopbacks 7.0.0.1/32 and 7.0.0.2/32 into
OSPF area 27. On R2, send packets from 7.0.0.1 to R1 and packets from 7.0.0.2
to R3.

```
R7(config)# interface Loopback1
R7(config-if)# ip address 7.0.0.1 255.255.255.255
R7(config)# interface Loopback2
R7(config-if)# ip address 7.0.0.2 255.255.255.255
R7(config)# router ospf 7
R7(config-router)# network 7.0.0.0 0.0.0.255 area 27

R2(config)# access-list 71 permit host 7.0.0.1
R2(config)# access-list 72 permit host 7.0.0.2

R2(config)# route-map RM_SEVENS permit 10
R2(config-route-map)# match ip address 71
R2(config-route-map)# set ip next-hop 10.0.12.1
R2(config)# route-map RM_SEVENS permit 20
R2(config-route-map)# match ip address 72
R2(config-route-map)# set ip next-hop 10.0.23.3

R2(config)# interface Ethernet0/0
R2(config-if)# ip policy route-map RM_SEVENS
```

Ethernet0/0 is R2's interface facing R7, where these packets arrive. Traffic
that matches neither entry is routed normally.

**Verify**

```
R2# show route-map RM_SEVENS
R7# traceroute 8.8.8.8 source 7.0.0.1
R7# traceroute 8.8.8.8 source 7.0.0.2
```

The first trace should go through R1 (10.0.12.1) and the second through R3
(10.0.23.3).

## 3. Match by protocol and port

Send only Telnet traffic to a different next hop:

```
access-list 101 permit tcp any any eq telnet

route-map RM_TCP permit 10
 match ip address 101
 set ip next-hop 9.9.9.9
```

Drop `eq telnet` to match all TCP. As before, apply it with `ip policy
route-map RM_TCP` on the incoming interface.
