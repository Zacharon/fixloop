# How the lab fits together

```mermaid
flowchart LR
  you[You: cloudlab command] --> node
  browser[Laptop browser :8099] --> svc
  subgraph node [k3s in one Docker container]
    svc[Service status] --> app[status pod]
    client[client pod] -- allowed by policy --> svc
    client -- DNS only --> dns[CoreDNS]
  end
  subgraph net [cloudlab-net, no internet]
    box[box] --> srv[srv: small web server]
  end
  tf[Terraform] --> node
  tf --> aws[moto: fake AWS :5566]
```

## Decisions

- **k3s in one Docker container, not a system install.** No boot service, and one command removes it. Cost: the container is privileged, and networking differs a little from a real node.
- **No k3d.** It was tried first. Its set-up looks for the node before a slow disk has finished creating it, so it failed both times here.
- **One node, with extras off.** Traefik, the load balancer, metrics and storage add-ons are disabled to save memory. Cost: no `kubectl top`, no Ingress practice.
- **A fixed address for the cluster.** On Docker's default network the node got a new address whenever another container started first, and
  Kubernetes then shut itself down with a clean exit. It looked like someone had stopped it.
- **Hard limits.** The cluster gets at most 1.5 GB of RAM, 2 CPUs and a low disk priority, so the desktop stays usable.
- **Loopback only.** Ports 6550, 8099 and 5566 bind to 127.0.0.1. Nothing is reachable from the network.
- **Checks look at the end state.** Any correct fix passes. Removing a probe, limit or policy to get traffic flowing does not.
- **The AWS part is an emulator.** It proves the Terraform applies. It does not prove how AWS enforces the policies.
