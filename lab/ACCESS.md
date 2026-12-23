# Repair the practice lab

Something in a practice lab is broken. Find the cause and fix it.

**You can run only these commands,** one per call, with no pipes, `&&` or redirects outside quotes:

- `kubectl --context cloudlab -n lab ...` for the Kubernetes tickets
- `docker exec cloudlab-box ...` and `docker exec cloudlab-srv ...` for the network and Linux tickets.
  For a pipeline inside a container: `docker exec cloudlab-srv sh -c '...'`
