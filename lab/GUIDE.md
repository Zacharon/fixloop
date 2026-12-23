# Repair the practice lab

You are the on-call engineer. Something in a practice lab is broken. Find the cause, fix it, and prove it works.

**You can run only these commands,** one per call, with no pipes, `&&` or redirects outside quotes:

- `kubectl --context cloudlab -n lab ...` for the Kubernetes tickets
- `docker exec cloudlab-box ...` and `docker exec cloudlab-srv ...` for the network and Linux tickets.
  For a pipeline inside a container: `docker exec cloudlab-srv sh -c '...'`

**Method**

1. Reproduce the complaint from the user's side.
2. Work from the outside in, and stop at the first layer that is wrong.
   Kubernetes: pods, events, readiness, service ports, network policy. Network: name, route, port, listener, firewall.
3. Change the one thing that is wrong. Keep probes, limits, permissions and policies in place. Removing a safety setting is not a fix.
4. Reproduce the complaint again. It has to work now.

**Good to know**

- The status app listens on 8000 and answers `/healthz` and `/readyz`. Its config map is `status-targets`. Good image: `homelab-status:1.0`.
- The client pod may reach DNS and the status app and nothing else.
- On srv, `web start` and `web stop` control the web server. It runs as the user `app` and reads `/etc/web.conf`.
- `kubectl edit` does not work here. Use `kubectl patch` or `kubectl set`.
