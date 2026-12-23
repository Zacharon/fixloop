# Write faults for a practice lab

You write realistic faults that test whether another AI agent can repair systems. That agent sees only your ticket. It does not see the
cause, your commands or this page.

**The lab**

- Kubernetes: one k3s node, namespace `lab`, exactly the manifest shown below. Pod security is `restricted`. No Traefik, no metrics server.
- Networking and Linux: two Alpine containers on one network. `srv` runs a small web server on port 8080, `box` is its client. Both are
  built from the files shown below. `/data` is a 2 MB tmpfs. `web start` and `web stop` control the server. Containers are new for every fault.

**Commands.** Each entry in `break` and `fix` is one line that starts with one of these words. There is no shell around it.

- `K ...`: kubectl in namespace `lab`. Allowed: patch, set, scale, delete, label, annotate, create, rollout, expose. No files, no `-n`, no `exec`.
  JSON goes in single quotes: `K patch svc/status --type=json -p '[{"op":"replace","path":"/spec/ports/0/port","value":81}]'`
- `SRV ...` or `BOX ...`: run a command in that container as root. For a pipeline use `SRV sh -c '...'`.
- `SRVD ...`: the same on srv, but left running in the background.

**The lab judges "fixed" like this**

- Kubernetes: the status app rolled out and ready, its readiness probe and memory limit still set, the page answers through the NodePort, the
  client pod reaches `http://status/healthz` by name, and the client still cannot reach the API server.
- Networking and Linux: `box` gets the page from `http://srv:8080/` with the text `lab web ok`, and the web server runs as user `app`.

**A good fault**

- Makes that judgement fail for sure, right after `break` runs, and stays broken without outside help.
- Can be undone by your own `fix`.
- Has one cause that happens in real life. Mix the areas and the layers. At least a third should need two steps of reasoning, where the first
  symptom points at the wrong place.
- Has a ticket in the words of a user or colleague: what they see, never the cause and never a hint at it.
- Is not a wrong image tag, wrong readiness path, wrong targetPort, low memory limit, wrong ConfigMap name, missing DNS egress rule, broken
  resolv.conf, nftables drop on 8080, web server bound to loopback, blackhole route, unreadable web.conf, deleted file held open, or a stray
  process on port 8080. Those exist already.
