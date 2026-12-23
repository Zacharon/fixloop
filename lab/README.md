# The lab

A small k3s cluster and two network containers that break on request. fixloop uses it to test repair agents.

```sh
./cloudlab up          # start (needs about 1.4 GB of free memory and Docker)
./cloudlab list        # all faults
./cloudlab start k3    # break something and print the ticket
./cloudlab check       # is it fixed?
./cloudlab down        # everything off
```

Nothing starts by itself: containers use `--restart=no`, there is no service, and every port is bound to 127.0.0.1.

- `n`, `l`, `k`: networking, Linux and Kubernetes faults written together with [the guide](GUIDE.md)
- `b`: faults written by another model from [this brief](AUTHOR.md), in [blind.json](blind.json)
- `t`: Terraform tasks against the cluster and a local AWS emulator

[How it fits together](docs/ARCHITECTURE.md) · Runbooks: [app not answering](docs/runbooks/pod-not-serving.md), [cannot connect](docs/runbooks/cannot-connect.md)
