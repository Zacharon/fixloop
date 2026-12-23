# Runbook: machine A cannot reach service B

First tell the three failures apart. They point at different layers.

| What you see | Usually means | Look at |
|---|---|---|
| Could not resolve host | DNS | `dig NAME`, `/etc/resolv.conf` |
| Connection refused, at once | Packet arrived, nothing is listening there | On B: `ss -ltnp`. Is it bound to 127.0.0.1? |
| Timeout | Packet or reply was dropped | Firewall on B, then `ip route get ADDRESS` on A |
| HTTP 502 or 503 | Network is fine, the app behind the proxy is not | The app's own log |

**Order that saves time**
1. Name: `dig +short NAME`. Then use the address directly.
2. Route: `ip route get ADDRESS`.
3. Port from A: `curl -v --max-time 5 http://ADDRESS:PORT`.
4. Listener on B: `ss -ltnp`.
5. Firewall on B: `nft list ruleset` or `ufw status`. With Docker, published ports can bypass ufw.
6. Still unclear: `tcpdump -ni any port PORT` on B while A tries. No packets means the problem is before B.

**Check it worked:** repeat the user's exact request from the user's machine, not from B.
