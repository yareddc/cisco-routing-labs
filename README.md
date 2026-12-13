# Cisco Routing Labs

Hands-on Cisco IOS lab walkthroughs from my CCNP-level practice, plus a small
Python script I use for moving files to and from remote hosts.

Each lab states the task, gives the configuration, explains why it works, and
lists the commands to verify it.

| Lab | Topics |
| --- | --- |
| [01 · BGP peering and redistribution](labs/01-bgp-peering-and-redistribution.md) | eBGP with MD5 authentication, mutual redistribution with OSPF and EIGRP, influencing a neighbor's best path with BGP origin |
| [02 · Static routing and IP SLA](labs/02-static-routing-ip-sla.md) | Tracked default routes with IP SLA, floating static routes, interface and next-hop static routes |
| [03 · Policy-based routing](labs/03-policy-based-routing.md) | Next-hop PBR, source-based routing, matching by protocol and port |

| Script | What it does |
| --- | --- |
| [secure_file_transfer.py](scripts/secure_file_transfer.py) | SFTP upload or download with Paramiko, with a SHA-256 integrity check of both copies |

## Lab topology

The labs share one topology: routers R1 to R7 in AS 64477, running OSPF and
EIGRP internally, with eBGP to ISP1 (AS 65550). Addresses follow `10.0.XY.Z`,
where X and Y are the two routers on a link and Z is the router number (for
example, `10.0.14.1` is R1 on the R1–R4 link). ISP addresses use the RFC 5737
documentation ranges (`203.0.113.0/24`, `198.51.100.0/24`).

Passwords in these labs (`cisco`) are lab values only.
