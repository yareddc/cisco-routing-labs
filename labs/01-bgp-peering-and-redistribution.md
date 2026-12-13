# Lab 01 · BGP peering and redistribution

## 1. eBGP peering with authentication

**Task:** R1 and R4 (AS 64477) peer with ISP1 (AS 65550). Use the password
`cisco` for the sessions.

```
R1(config)# router bgp 64477
R1(config-router)# neighbor 203.0.113.2 remote-as 65550
R1(config-router)# neighbor 203.0.113.2 password cisco

R4(config)# router bgp 64477
R4(config-router)# neighbor 198.51.100.2 remote-as 65550
R4(config-router)# neighbor 198.51.100.2 password cisco
```

`neighbor … password` enables TCP MD5 authentication (RFC 2385) on the BGP
session. Both sides must use the same password, or the session stays in Active
and the router logs `No MD5 digest from …` or `Invalid MD5 digest from …`.

**Verify**

```
show ip bgp summary
show ip bgp neighbors 203.0.113.2 | include BGP state
show ip route bgp
```

## 2. Mutual redistribution with OSPF and EIGRP

**Task:** On R1, redistribute connected routes into BGP. Redistribute both ways
between BGP and OSPF on R1, and between BGP and EIGRP 10 on R4.

```
R1(config)# router bgp 64477
R1(config-router)# redistribute connected
R1(config-router)# redistribute ospf 1
R1(config)# router ospf 1
R1(config-router)# redistribute bgp 64477 subnets

R4(config)# router bgp 64477
R4(config-router)# redistribute eigrp 10
R4(config)# router eigrp 10
R4(config-router)# redistribute bgp 64477 metric 10000 10 255 1 1500
```

- EIGRP has no default seed metric for external routes, so `redistribute`
  needs a metric: bandwidth (kbps), delay (tens of µs), reliability, load and MTU.
- On older IOS releases, OSPF only takes classful networks unless you add
  `subnets`. Newer releases add it automatically.
- iBGP-learned routes are not redistributed into an IGP by default
  (`bgp redistribute-internal` changes that). That default helps prevent loops
  when two routers both redistribute.

**Verify**

```
show ip bgp
show ip route ospf
show ip route eigrp
show ip ospf database external
```

## 3. Influence ISP1's best path without touching ISP1

**Task:** Make ISP1 choose the path through R4 (198.51.100.1) to reach
1.0.0.0/8. Make no changes on ISP1.

```
R4(config)# router bgp 64477
R4(config-router)# network 1.0.0.0
```

**Why it works:** R1 advertises 1.0.0.0/8 through `redistribute connected`, so
ISP1 learns it with origin *incomplete* (`?`). A `network` statement on R4
advertises the same prefix with origin *IGP* (`i`). When weight, local
preference, AS-path length and the rest are equal, BGP prefers origin IGP over
incomplete, so ISP1 picks R4. The `network` statement only advertises a prefix
that is already in R4's routing table with exactly that mask (here, learned
through the IGP).

**Verify** (from ISP1, read-only)

```
show ip bgp 1.0.0.0
```

The best path (`>`) should point to 198.51.100.1 with origin `i`.
