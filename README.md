# Meridian network incident response

An investigation of a router breach at a fictional company, Meridian Financial Services. Someone changed the settings on its routers overnight. We worked out what happened from the logs, analysed the threat, fixed the network and tested the fixes. The network was simulated in Cisco Packet Tracer.

![Attack path](images/attack-path.png)

## What happened

On 23 October, an outside address:

1. Failed three SSH logins to a router (NT-PE01), then a matching login succeeded.
2. Was allowed in by a new access list, minutes after a new administrator account appeared.
3. Was probably behind an unscheduled login to a second router (NT-CORE01) and a hidden tunnel between the two.
4. Received a small file transfer from the first router, which then stopped sending its logs.

**Root cause:** NT-PE01 accepted SSH connections from any address.

The report marks every finding as confirmed, probable or inconclusive. We could not prove who the attacker was, what the tunnel was for, or that any data was stolen.

## Config Checker

The incident was opened about 31 hours after the first changes. [Config Checker](config-checker/config_checker.py) is a short Python program that would show them much sooner. It compares each device's approved settings with its current ones and raises an alert when a change touches a user account, access list, SSH rule, tunnel, static route, logging or port mirroring.

```
python config-checker/config_checker.py
```

It needs only Python 3. On this incident it raises 11 alerts:

| Device | Alerts | What it found |
|---|---|---|
| NT-PE01 | 8 | New admin account, access list and SSH rule, tunnel, static route, logging removed |
| NT-ACC02 | 2 | Port mirroring |
| NT-CORE01 | 1 | Tunnel |
| NT-PE02 | 0 | No changes |

It only reports changes. It does not block them, and it cannot find a weakness that is already in the approved copy.

## The fixes

| Fix | Proof |
|---|---|
| Removed the hidden tunnel and its route | [Screenshot](images/tunnel-removed.png) |
| Removed the unexplained port mirroring | [Screenshot](images/port-mirroring-removed.png) |
| Blocked SSH from outside | [Connection times out](images/external-ssh-blocked.png), [12 blocked matches](images/edge-filter-matches.png) |
| Restored central logging | [Screenshot](images/logging-restored.png) |

We also removed the unauthorized account, limited router and switch logins to the management network, and changed the passwords. Normal traffic still worked afterwards.

## Files

- [incident-report.pdf](incident-report.pdf): the full report, with the timeline, STRIDE analysis, vulnerabilities, fixes and limitations
- [presentation.pdf](presentation.pdf): the slides
- [meridian-remediated.pkt](meridian-remediated.pkt): the fixed network, for Cisco Packet Tracer
- [images](images): the [original network](images/topology.png), [attack stages](images/attack-stages.png) and test screenshots

Password values were removed from the config files here.

## Team

- **Fatima El-Sayed:** investigation
- **Mohamed Anan:** threat analysis and Config Checker
- **Roaa Emam:** fixes and testing
