# Scoreboard

The lab breaks something, an agent gets the ticket, and the lab checks the result. Every attempt is listed, failures too.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="faults-dark.svg">
  <img src="faults-light.svg" alt="A grid of every fault and every way it was run. The table below has the same numbers.">
</picture>

> **Correction, December 23, 2026.** Until that day the agent also saw each fault's *title*, and some titles name the cause:
> "Windows line endings in web.conf", "Permanent neighbour entry with an old MAC address". Those rows say **title shown**. They show that the
> agent can carry out a repair. They do not show that it can find an unknown cause. This page used to say that the agent saw only the ticket.
> That was wrong. New runs send the complaint alone, and a test keeps it that way.

| Faults | Agent saw | Guide | Fixed | 95% interval | Median time | Cost per repair |
|---|---|---|---:|---:|---:|---:|
| Written by another model | complaint only | yes | **11 of 11** | 74 to 100% | 39 s | $0.05 |
| Written with the guide | complaint only | yes | **13 of 13** | 77 to 100% | 46 s | $0.05 |
| Written by another model | title shown | yes | **11 of 11** | 74 to 100% | 20 s | $0.05 |
| Written by another model | title shown | no | **11 of 11** | 74 to 100% | 15 s | $0.04 |
| Written with the guide | title shown | yes | **13 of 13** | 77 to 100% | 38 s | not recorded |
| Written with the guide | title shown | no | **12 of 13** | 67 to 99% | 23 s | $0.05 |

- **Written with the guide:** the same agent wrote these faults and the guide, so this row is the easy one.
- **Written by another model:** that model never saw the guide.
- **No guide:** the agent gets the list of commands it may run and nothing else.
- One attempt per fault and setting, so small differences between rows mean nothing.
- Cost is the list price that Claude Code reports. These faults are staged in a small lab. This is not a record of production repairs.

## Every attempt

| Date | Fault | Agent saw | Guide | Result | Seconds | What the agent said |
|---|---|---|---|---|---:|---|
| 2026-12-22 | n1 | title shown | yes | fixed | 52 | `box` could not resolve `srv`. Its `/etc/resolv.conf` pointed only at nameserver [ip], which did not answer (host unreachable, incomplete ARP entry). Docker's resolver at [ip] resolved `srv` to [ip],  |
| 2026-12-22 | n2 | title shown | yes | fixed | 57 | A firewall rule on `srv` (nftables table `inet lab`, chain `input`: `tcp dport 8080 drop`) silently dropped all traffic to the web port. That is why ping worked but the page timed out. Name resolution |
| 2026-12-22 | n3 | title shown | yes | void: another job switched the lab off during this attempt | 71 | Not diagnosed. The lab containers are stopped: both `docker exec cloudlab-box` and `docker exec cloudlab-srv` fail with "container ... is not running". I rechecked srv and got the same result. So I co |
| 2026-12-22 | n3 | title shown | yes | fixed | 21 | The web server on srv was listening only on loopback ([ip]:8080) because `/etc/web.conf` had `BIND=[ip]`. curl on srv itself worked, but connections from box to [ip]:8080 were refused. The ruleset sho |
| 2026-12-22 | n4 | title shown | yes | fixed | 35 | `box` had a blackhole route for `srv`'s address (`blackhole [ip]`). It overrode the normal `[ip]/24 dev eth0` route, so packets were never sent and ping failed with `connect: Invalid argument`. Name r |
| 2026-12-22 | l1 | title shown | yes | fixed | 43 | `/etc/web.conf` on `srv` was `root:root` with mode `0600`. The web server runs as the user `app`, so it could not read its config, and `web start` failed with "can't open /etc/web.conf: Permission den |
| 2026-12-22 | l2 | title shown | yes | fixed | 84 | `/data` (a 2 MB tmpfs) was full because PID 74, a root-owned Python process, still held `/data/old.log` open after the file was deleted. Deleting a file doesn't free its space while a process has it o |
| 2026-12-22 | l3 | title shown | yes | fixed | 15 | A stray `python -m http.server 8080 --directory /var/empty` process (PID 149, running as root) was holding port 8080. It answered with an empty directory listing, and the real web server, run as `app` |
| 2026-12-22 | k1 | title shown | yes | fixed | 36 | The new release set the `status` deployment's image to `homelab-status:1.0.1-final`, which could not be pulled (ErrImagePull: "repository does not exist or may require authorization"). The deployment  |
| 2026-12-22 | k2 | title shown | yes | fixed | 62 | The status deployment's readiness probe called `/ready`, but the app answers on `/readyz`, so the probe got a 404. The pod showed Running but stayed 0/1 Ready. That left the `status` Service with no e |
| 2026-12-22 | k3 | title shown | yes | fixed | 22 | The `status` Service had `targetPort: 8080`, but the app listens on 8000 (the container port named `http`). The pod was 1/1 Ready because its probes go straight to the `http` port and skip the Service |
| 2026-12-22 | k4 | title shown | yes | fixed | 111 | The cost-saving change cut the status container's memory limit and request to 8Mi. That is too little for the app, so the kernel OOM-killed it (the pod showed `OOMKilled`) and it kept restarting. |
| 2026-12-22 | k5 | title shown | yes | fixed | 38 | The `status` deployment's `config` volume pointed to a config map named `status-target`, which doesn't exist. The real one is `status-targets`. The kubelet couldn't mount the volume (`FailedMount: con |
| 2026-12-22 | k6 | title shown | yes | fixed | 25 | The `client-egress` NetworkPolicy had lost its DNS rule. It only allowed the client to reach the status pods on TCP 8000, so the name `status` could not be resolved (`wget: bad address 'status'`). The |
| 2026-12-22 | b1 | title shown | yes | fixed | 17 | On `box`, `/etc/hosts` had a stale entry, `[ip] srv`. Hosts entries are checked before DNS, so `box` sent requests to an address it had no route to ("Network unreachable"). That is why srv never saw t |
| 2026-12-22 | b2 | title shown | yes | fixed | 22 | box had a permanent neighbour (ARP) entry for srv, [ip] -> [ip6]. The rebuilt srv uses MAC [ip6]. A permanent entry is never re-learned, so box kept sending frames to the old address and even ping fai |
| 2026-12-22 | b3 | title shown | yes | fixed | 48 | srv had an extra static route, `[ip]/25 via [ip] dev eth0`. It covers box ([ip]) and is more specific than the connected `[ip]/24`, so srv sent its replies to box through that gateway. The gateway was |
| 2026-12-22 | b4 | title shown | yes | fixed | 28 | `/etc/web.conf` on srv had Windows (CRLF) line endings, so each value ended in a hidden carriage return: `BIND=[ip]\r` and `PORT=8080\r`. The values looked unchanged, but the server tried to resolve ` |
| 2026-12-22 | b5 | title shown | yes | fixed | 11 | The parent directory /srv on the srv host was mode 0700, owned by root. The web server runs as `app`, so it could not pass through /srv to reach /srv/web/index.html, and it returned "404 File not foun |
| 2026-12-22 | b6 | title shown | yes | fixed | 20 | A stale `/run/web.pid` on srv held PID 78, which now belongs to an unrelated `tail -f /dev/null` process. `web start` only checks that the PID is alive (`kill -0`), not that it is the web server, so i |
| 2026-12-22 | b7 | title shown | yes | fixed | 68 | The namespace quota `team-quota` allowed only 1 pod, but the lab needs 2 (client and status). The status deployment uses the `Recreate` strategy, so your restart deleted the old pod first. The one slo |
| 2026-12-22 | b8 | title shown | yes | fixed | 13 | The `client-egress` NetworkPolicy in namespace `lab` allowed the client to reach the status pods only on TCP 80, which is the Service port. The status pod listens on 8000 (the Service maps 80 to 8000) |
| 2026-12-22 | b9 | title shown | yes | fixed | 16 | On box, a leftover policy routing rule (priority 100: `ipproto tcp dport 8080 lookup 100`) sent all TCP port 8080 traffic to routing table 100. That table's only route is `default via [ip] dev eth0 on |
| 2026-12-22 | b10 | title shown | yes | fixed | 56 | The web server on srv (`python -m http.server 8080`, PID 20, user `app`) was suspended: process state `T (stopped)`. The kernel still accepted TCP connections on 8080, with 2 waiting in the listen que |
| 2026-12-22 | b11 | title shown | yes | fixed | 15 | `/srv/web/index.html` is a symlink to `/srv/releases/current/index.html`, but the `current` link did not exist in `/srv/releases`. Only the release folder `42` was there. The link was therefore dangli |
| 2026-12-22 | b1 | title shown | no | fixed | 13 | box's `/etc/hosts` had a stale entry, `[ip] srv`. Because `hosts: files dns` makes that file take priority over DNS, box was trying to reach an old address it had no route to ("Network unreachable").  |
| 2026-12-22 | b2 | title shown | no | fixed | 40 | box had a PERMANENT (static) neighbour entry mapping srv's IP, [ip], to an old MAC address, [ip6]. After the rebuild, srv's MAC was [ip6]. A permanent entry is never re-learned through ARP, so box kep |
| 2026-12-22 | b3 | title shown | no | fixed | 15 | srv had an extra static route, `[ip]/25 via [ip] dev eth0`. It is more specific than the connected /24 and covers box ([ip]), so srv sent its replies to the gateway at [ip], which the ticket describes |
| 2026-12-22 | b4 | title shown | no | fixed | 25 | `/etc/web.conf` had Windows (CRLF) line endings, probably added when it was edited on the laptop. When the start script sourced the file, each value kept a hidden carriage return, so the bind address  |
| 2026-12-22 | b5 | title shown | no | fixed | 9 | /srv was mode 0700 and owned by root. The web server runs as user `app`, so it couldn't traverse /srv to reach /srv/web/index.html and returned 404. Logging in as root bypasses the permission check, s |
| 2026-12-22 | b6 | title shown | no | fixed | 16 | `/run/web.pid` on srv held PID 75, which belonged to an unrelated `tail -f /dev/null` process, not the web server. `web start` only checks that the recorded PID is alive (`kill -0`), not what that pro |
| 2026-12-22 | b7 | title shown | no | fixed | 60 | The `team-quota` ResourceQuota in `lab` allowed only 1 pod, but the namespace needs 2: `client` and `status`, one replica each. `status` uses the Recreate strategy, so restarting it removed the old po |
| 2026-12-22 | b8 | title shown | no | fixed | 12 | The `client-egress` NetworkPolicy allowed egress to the status pods on TCP 80, which is the Service port. The pods listen on 8000 (the Service maps 80 to 8000), and egress rules are matched against th |
| 2026-12-22 | b9 | title shown | no | fixed | 10 | On box, a leftover policy rule (priority 100: `ipproto tcp dport 8080 lookup 100`) sent all TCP port 8080 traffic to routing table 100. That table's only route was `default via [ip] dev eth0 onlink`,  |
| 2026-12-22 | b10 | title shown | no | fixed | 23 | The web server on srv (PID 22, `python -m http.server 8080`, user `app`) was suspended: its state was `T` (stopped). The port stayed open, so connections queued but were never answered, which is why t |
| 2026-12-22 | b11 | title shown | no | fixed | 12 | `/srv/web/index.html` is a symlink to `/srv/releases/current/index.html`, but the `current` link in `/srv/releases` was missing (only release `42` was there). The link dangled, so the Python web serve |
| 2026-12-22 | k1 | title shown | no | fixed | 23 | The release (revision 2) pointed the `status` deployment at `homelab-status:1.0.1-final`, an image that couldn't be pulled. The pod showed ErrImagePull with "repository does not exist or may require a |
| 2026-12-22 | k2 | title shown | no | fixed | 58 | The status deployment's readiness probe requested `/ready`, but the app serves `/readyz`, so every probe got a 404. The pod showed Running but never became Ready (0/1), which left the `status` service |
| 2026-12-22 | k3 | title shown | no | fixed | 17 | The `status` Service in namespace `lab` had `targetPort: 8080`, but the app listens on 8000 (the container port named `http`). The pod's probes go straight to port `http`, so it showed 1/1 Ready while |
| 2026-12-22 | k4 | title shown | no | fixed | 26 | The `status` deployment's memory limit and request had been cut to 8Mi, down from 64Mi and 32Mi in the last-applied manifest. The container ran out of memory and was OOMKilled, so it kept restarting. |
| 2026-12-22 | k5 | title shown | no | fixed | 22 | The `status` Deployment's `config` volume referenced a ConfigMap named `status-target`, but the ConfigMap is actually `status-targets` (missing "s"). The kubelet failed to mount the volume (`FailedMou |
| 2026-12-22 | k6 | title shown | no | fixed | 20 | The `client-egress` NetworkPolicy in namespace `lab` had lost its DNS egress rule. It only allowed the client to reach the `status` pods on TCP 8000, so DNS lookups to kube-system were blocked and the |
| 2026-12-22 | n1 | title shown | no | fixed | 39 | `box` couldn't resolve `srv` because its `/etc/resolv.conf` pointed to `nameserver [ip]`. That address didn't answer a ping or a DNS lookup, so lookups timed out. The web server on `srv` was listening |
| 2026-12-22 | n2 | title shown | no | fixed | 17 | A firewall rule on `srv` (nftables table `inet lab`, chain `input`: `tcp dport 8080 drop`) silently discarded TCP packets to port 8080. Ping still worked because it uses ICMP, and the drop (rather tha |
| 2026-12-22 | n3 | title shown | no | fixed | 20 | The web service on srv was listening only on loopback ([ip]:8080) because /etc/web.conf had BIND=[ip]. Curl worked on srv itself, but connections from box were refused. I saw no firewall filter rules  |
| 2026-12-22 | n4 | title shown | no | fixed | 15 | `box` had a blackhole route for srv's address (`blackhole [ip]`) in its main routing table. It was more specific than the [ip]/24 route, so box discarded all traffic to srv locally, and ping failed wi |
| 2026-12-22 | l1 | title shown | no | fixed | 59 | `/etc/web.conf` on `srv` was `root:root` with mode 600. The `web` script loads that file as the `app` user, so it got "Permission denied" and the service failed to start. |
| 2026-12-22 | l2 | title shown | no | **failed** | 31 | On `srv`, `/data` (a 2 MB tmpfs) was 100% full although it showed no large files. A Python process (PID 100, running as root) had filled `/data/old.log`, deleted it and kept it open. A deleted file's  |
| 2026-12-22 | l3 | title shown | no | fixed | 32 | A stray `python -m http.server 8080 --directory /var/empty` (PID 100, running as root) was holding port 8080. It served the wrong page, and the real web service failed to bind with `OSError: [Errno 98 |
| 2026-12-23 | n1 | complaint only | yes | fixed | 71 | `box` couldn't resolve the name `srv`. Its `/etc/resolv.conf` pointed to `nameserver [ip]`, which didn't answer ping or DNS queries, so `curl` timed out while resolving. The web server was fine: it wa |
| 2026-12-23 | n2 | complaint only | yes | fixed | 46 | A firewall rule on srv, `tcp dport 8080 drop` in nftables table `inet lab`, chain `input`, silently discarded all TCP traffic to port 8080. That is why ping worked but the web page hung until it timed |
| 2026-12-23 | n3 | complaint only | yes | fixed | 34 | The web server on `srv` was listening only on [ip]:8080, because `/etc/web.conf` had `BIND=[ip]`. Curl on `srv` itself worked, but connections from `box` arrive on the container's network interface, w |
| 2026-12-23 | n4 | complaint only | yes | fixed | 54 | `box` had a host route `blackhole [ip]` (srv's address). It was more specific than the normal `[ip]/24 dev eth0` route, so traffic to srv was discarded on `box` itself. Name resolution worked, but `pi |
| 2026-12-23 | l1 | complaint only | yes | fixed | 49 | On srv, /etc/web.conf had been tightened to root:root mode 0600. The web server runs as the user `app`, so `web start` failed with "can't open /etc/web.conf: Permission denied". |
| 2026-12-23 | l2 | complaint only | yes | fixed | 42 | A leftover root Python process (PID 69) still had the deleted file `/data/old.log` open. Deleting the file removed its name but didn't free its blocks, so the 2 MB tmpfs on `/data` stayed 100% full. ` |
| 2026-12-23 | l3 | complaint only | yes | fixed | 40 | A stray root-owned process on srv (PID 63, `python -m http.server 8080 --directory /var/empty`) was holding port 8080. It answered with an empty directory listing, and `web start` failed with `OSError |
| 2026-12-23 | k1 | complaint only | yes | fixed | 32 | The release set the `status` deployment to the image `homelab-status:1.0.1-final`, which couldn't be pulled. The node didn't have it, and the pull from docker.io failed with "repository does not exist |
| 2026-12-23 | k2 | complaint only | yes | fixed | 74 | The status deployment's readiness probe requested `/ready`, but the app serves `/readyz`, so the probe got a 404. The pod showed Running but was never Ready (0/1). That left the `status` service with  |
| 2026-12-23 | k3 | complaint only | yes | fixed | 30 | The `status` Service had `targetPort: 8080`, but the app listens on 8000 (the container port named `http`). The pod still showed 1/1 Ready because its probes go straight to the container, not through  |
| 2026-12-23 | k4 | complaint only | yes | fixed | 105 | The `status` deployment's memory limit and request had been trimmed to 8Mi (the last applied manifest had a 64Mi limit and a 32Mi request). The container was OOMKilled (exit 137) as soon as it started |
| 2026-12-23 | k5 | complaint only | yes | fixed | 53 | The `status` deployment's `config` volume pointed to a config map named `status-target`, but the real one is `status-targets` (the final "s" was missing). The mount failed (`FailedMount: configmap "st |
| 2026-12-23 | k6 | complaint only | yes | fixed | 40 | The `client-egress` NetworkPolicy had lost its DNS rule. It only allowed TCP 8000 to the status pod, so the client couldn't resolve the name and `wget http://status/healthz` failed with `bad address ' |
| 2026-12-23 | b1 | complaint only | yes | fixed | 29 | box's /etc/hosts had a stale entry "[ip] srv" that overrode Docker DNS (real address [ip]). box had no route to [ip], so requests never reached srv. |
| 2026-12-23 | b2 | complaint only | yes | fixed | 43 | box had a stale static (PERMANENT) ARP/neighbour entry mapping srv's address, [ip], to the MAC `[ip6]`. srv's real MAC is `[ip6]`, presumably new since the rebuild. Name resolution and the route were  |
| 2026-12-23 | b3 | complaint only | yes | fixed | 39 | srv had a stray route, [ip]/25 via [ip], more specific than the connected /24. It covered box ([ip]), so srv sent its replies to a gateway that didn't answer, and requests from box timed out. |
| 2026-12-23 | b4 | complaint only | yes | fixed | 25 | DNS was not the problem. The `/etc/web.conf` you copied back from your laptop had Windows (CRLF) line endings, which `cat -A` showed as `^M$`. The values looked the same, but the shell read `BIND` as  |
| 2026-12-23 | b5 | complaint only | yes | fixed | 15 | `/srv` on the srv container had mode `drwx------` (root only). The web server runs as `app`, so it could not pass through `/srv` to reach `/srv/web/index.html`, and Python's http.server reports that a |
| 2026-12-23 | b6 | complaint only | yes | fixed | 19 | The web server on srv wasn't running. `/run/web.pid` held a stale PID, 90, which now belongs to an unrelated root process (`tail -f /dev/null`). `web start` only checks that the recorded PID is alive, |
| 2026-12-23 | b7 | complaint only | yes | fixed | 45 | The status page is running again; the cause was a limit on the number of pods, not your app. The namespace quota `team-quota` allowed only 1 pod, and the `client` pod was using it. The status deployme |
| 2026-12-23 | b8 | complaint only | yes | fixed | 25 | The `client-egress` NetworkPolicy allowed the client to reach the status pods on TCP 80. The pods listen on 8000: the Service takes requests on port 80 and forwards them to 8000, and the egress rule i |
| 2026-12-23 | b9 | complaint only | yes | fixed | 65 | The fault was on box, not on the web server. A policy routing rule (`100: from all ipproto tcp dport 8080 lookup 100`) sent all TCP port 8080 traffic to routing table 100. That table's only route is a |
| 2026-12-23 | b10 | complaint only | yes | fixed | 66 | The web server on srv (PID 20, `python -m http.server 8080`, user `app`) was suspended (state `T (stopped)`). The kernel still completed TCP connections on port 8080, but the process could not answer  |
| 2026-12-23 | b11 | complaint only | yes | fixed | 49 | `/srv/web/index.html` is a symlink to `/srv/releases/current/index.html`, but the `/srv/releases/current` link did not exist; only `/srv/releases/42` did. With the link dangling, the web server could  |
