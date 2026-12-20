# Security policy — Latitude Security Lab

Latitude Security Lab is intended for defensive and authorized diagnostics only.

- Network discovery and port auditing require an explicit authorization checkbox.
- The GUI accepts private IPv4 ranges only and limits a scan target to at most 256 addresses.
- Discovery uses Nmap host discovery. Port auditing checks the top 50 TCP ports with a connect scan; it does not run exploit scripts.
- Lynis checks the local system configuration.
- UFW reports firewall status; the interface does not silently change firewall policy.
- ClamAV performs an on-demand scan of the current user's Downloads folder.
- Wireshark and tcpdump are launched as separate tools. Packet capture can reveal private data and must be restricted to authorized traffic.

The UI restrictions are guardrails, not legal permission. The operator remains responsible for written authorization and applicable rules. Do not scan networks you do not own or administer.
