# Runbook: a Kubernetes app is not answering

**Use this when** a page or API behind a Service fails. Work from the pod outwards and stop at the first bad layer.

| # | Ask | Command | Bad sign |
|---|---|---|---|
| 1 | Did it start? | `kubectl -n NS get pods` | ImagePullBackOff, CreateContainerConfigError, ContainerCreating |
| 2 | Why not? | `kubectl -n NS describe pod POD` (Events, at the end) | The reason is usually written here |
| 3 | Is it crashing? | `kubectl -n NS logs POD --previous` | Exit code 137 often means it ran out of memory |
| 4 | Is it ready? | READY column, then Events | 0/1: the readiness probe fails |
| 5 | Does the service have a pod? | `kubectl -n NS get endpointslices` | Empty: wrong selector, or pod not ready |
| 6 | Does the app answer directly? | `kubectl -n NS port-forward deploy/APP 9000:PORT` | Works here but not through the service: wrong targetPort |
| 7 | Does it work from inside? | `kubectl -n NS exec deploy/CLIENT -- wget -qO- http://SVC` | Name error: DNS or egress policy. Timeout or refused: check NetworkPolicy too, because k3s refuses blocked traffic |

**Undo a bad release:** `kubectl -n NS rollout undo deploy/APP`, then `rollout status`.

**Check it worked:** the page answers for a user, and restarts stay flat for five minutes.

**Escalate when** the node itself is NotReady, or several apps fail at once.
