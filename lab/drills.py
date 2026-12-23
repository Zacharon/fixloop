"""The drills: what gets broken, the ticket you see, hints, and the answer.

Spoilers below. Use `cloudlab ticket`, `hint` and `check` instead of reading this file.
`do` is a list of shell commands. K = kubectl in the lab namespace, SRV and BOX = the two network containers.
"""
import json
from pathlib import Path

PATCH = "K patch {0} --type=json -p '{1}'"
DRILLS = {
    # ---------------------------------------------------------------- Kubernetes
    "k1": dict(area="Kubernetes", title="Release that never goes live", level=1,
        ticket="We shipped a new version of the status app ten minutes ago. The page is down and the deploy never finished.",
        do=["K set image deploy/status status=homelab-status:1.0.1-final"],
        hints=["Start with `kubectl -n lab get pods`. What does the STATUS column say?",
               "`kubectl -n lab describe pod -l app=status` and read Events from the bottom."],
        answer="The deployment points at an image tag that does not exist, so the pod sits in ErrImagePull/ImagePullBackOff.\n"
               "Fix: `kubectl -n lab rollout undo deploy/status` (or set the image back to homelab-status:1.0)."),
    "k2": dict(area="Kubernetes", title="Running, but no traffic", level=1,
        ticket="The status pod says Running and its log looks normal, but every request to the page fails.",
        do=[PATCH.format("deploy/status", '[{"op":"replace","path":"/spec/template/spec/containers/0/readinessProbe/httpGet/path","value":"/ready"}]')],
        hints=["Look at the READY column, not only STATUS.",
               "`kubectl -n lab get endpointslices` shows whether the service has a ready pod behind it. Then read the pod's Events."],
        answer="The readiness probe asks for /ready, which returns 404. A pod that is not ready is left out of the service.\n"
               "Fix: set the readinessProbe path back to /readyz (`kubectl -n lab edit deploy/status`)."),
    "k3": dict(area="Kubernetes", title="Healthy pod, refused connection", level=2,
        ticket="The pod is Running and 1/1 Ready, but the service refuses connections. Nobody admits to changing anything.",
        do=[PATCH.format("svc/status", '[{"op":"replace","path":"/spec/ports/0/targetPort","value":8080}]')],
        hints=["Prove the app itself works: `kubectl -n lab port-forward deploy/status 9000:8000`, then curl localhost:9000.",
               "Compare the service's targetPort with the port the container listens on."],
        answer="The service sends traffic to port 8080. The container listens on 8000 (named `http`).\n"
               "Fix: set the service targetPort back to `http`."),
    "k4": dict(area="Kubernetes", title="Restart loop after a cost saving", level=2,
        ticket="Someone trimmed resources to save money. The status app now restarts over and over.",
        do=[PATCH.format("deploy/status", '[{"op":"replace","path":"/spec/template/spec/containers/0/resources","value":{"requests":{"cpu":"20m","memory":"8Mi"},"limits":{"memory":"8Mi"}}}]')],
        hints=["`kubectl -n lab describe pod -l app=status`: find Last State or the reason for the failure, and the exit code.",
               "What is the memory limit now, and what was it in k8s/lab.yaml?"],
        answer="The memory limit was cut to 8Mi, so the kernel kills Python while it starts (OOMKilled, exit code 137).\n"
               "Fix: put the limit back to 64Mi and the request to 32Mi."),
    "k5": dict(area="Kubernetes", title="Pod stuck before it starts", level=2,
        ticket="After a config clean-up the status app will not start. There are no application logs at all.",
        do=[PATCH.format("deploy/status", '[{"op":"replace","path":"/spec/template/spec/volumes/0/configMap/name","value":"status-target"}]')],
        hints=["No logs means the container never ran. Events will say why.",
               "`kubectl -n lab get configmap` and compare names carefully."],
        answer="The deployment mounts a ConfigMap called `status-target`. The real one is `status-targets`.\n"
               "Fix: correct the name in the deployment's volumes."),
    "k6": dict(area="Kubernetes", title="Works outside, fails inside", level=3,
        ticket="The page opens from the laptop, but the client app inside the cluster cannot reach http://status. It worked before the network tidy-up.",
        do=[PATCH.format("networkpolicy/client-egress", '[{"op":"remove","path":"/spec/egress/1"}]')],
        hints=["Test from the client: `kubectl -n lab exec deploy/client -- wget -qO- -T 5 http://status/healthz`. Is it a name error or a connection error?",
               "Try the service's IP address instead of its name. If that works, what is broken? Then read the NetworkPolicy."],
        answer="The client's egress policy lost its DNS rule, so names no longer resolve. The IP address still works.\n"
               "Fix: restore the rule that allows port 53 (UDP and TCP) to kube-system. Deleting the policy is not a fix."),
    # ---------------------------------------------------------------- Networking
    "n1": dict(area="Networking", title="Name does not resolve", level=1,
        ticket="From `box`, http://srv:8080 fails. The web team says their server is fine.",
        do=["BOX sh -c \"echo 'nameserver 10.203.0.250' > /etc/resolv.conf\""],
        hints=["`cloudlab shell`, then split it: `dig srv` tests the name, `curl http://10.203.0.10:8080` tests the server.",
               "Which resolver is the box using? Docker's own is 127.0.0.11."],
        answer="/etc/resolv.conf points at a resolver that does not exist.\nFix, on box: `echo 'nameserver 127.0.0.11' > /etc/resolv.conf`."),
    "n2": dict(area="Networking", title="Ping works, web times out", level=2,
        ticket="`box` can ping `srv`, but the web page on port 8080 hangs until it times out.",
        do=["SRV nft add table inet lab", "SRV nft add chain inet lab input '{ type filter hook input priority 0 ; policy accept ; }'",
            "SRV nft add rule inet lab input tcp dport 8080 drop"],
        hints=["A timeout and a refusal mean different things. Which one is this?",
               "Is the server listening? `cloudlab shell srv`, then `ss -ltnp` and `nft list ruleset`."],
        answer="A firewall rule on srv drops TCP 8080. Dropped packets cause a timeout; a closed port would refuse at once.\n"
               "Fix, on srv: `nft -a list chain inet lab input`, then `nft delete rule inet lab input handle N`."),
    "n3": dict(area="Networking", title="Works on the server only", level=2,
        ticket="On `srv` itself, curl to localhost:8080 works. From `box` the connection is refused.",
        do=["SRV web stop", "SRV sed -i 's/^BIND=.*/BIND=127.0.0.1/' /etc/web.conf", "SRV web start"],
        hints=["Refused straight away means the packet arrived and nothing was listening on that address.",
               "On srv, `ss -ltn`: look at the local address, not only the port. Settings are in /etc/web.conf."],
        answer="The web server listens on 127.0.0.1 only.\nFix, on srv: set BIND=0.0.0.0 in /etc/web.conf, then `web stop; web start`."),
    "n4": dict(area="Networking", title="One server unreachable", level=3,
        ticket="`box` cannot reach `srv` at all, not even by ping. The name resolves to the right address and srv is healthy.",
        do=["BOX ip route add blackhole 10.203.0.10/32"],
        hints=["Ask the kernel how it would send the packet: `ip route get 10.203.0.10`.",
               "`ip route` lists every route. The most specific one wins."],
        answer="A /32 blackhole route for srv beats the normal /24 route, so packets are discarded.\n"
               "Fix, on box: `ip route del blackhole 10.203.0.10/32`."),
    # ---------------------------------------------------------------- Linux
    "l1": dict(area="Linux", title="Permission denied after a hardening pass", level=1,
        ticket="The web service on `srv` will not start since someone hardened the file permissions.",
        do=["SRV web stop", "SRV sh -c 'chown root:root /etc/web.conf && chmod 600 /etc/web.conf'", "SRV web start || true"],
        hints=["On srv, run `web start` and read the message. Which user does the service run as? (`cat /usr/local/bin/web`)",
               "`ls -l /etc/web.conf`. Give the app user the least access that works."],
        answer="/etc/web.conf is root-only, but the service runs as `app`.\n"
               "Fix, on srv: `chgrp app /etc/web.conf && chmod 640 /etc/web.conf`, then `web start`. World-writable is not accepted."),
    "l2": dict(area="Linux", title="Disk full, but no big files", level=3,
        ticket="The web service on `srv` cannot write its log: no space left on /data. Someone already deleted the big file and it did not help.",
        do=["SRV web stop", "SRV rm -f /data/web.log",
            "SRVD python -c \"import os,time;f=open('/data/old.log','wb',0)\ntry:\n  while True: f.write(b'x'*4096)\nexcept OSError: pass\nos.unlink('/data/old.log');time.sleep(86400)\"",
            "WAIT sh -c 'test ! -e /data/old.log && df -P /data | grep -q 100%'", "SRV web start || true"],
        hints=["Compare `df -h /data` with `du -sh /data`. Why would they disagree?",
               "A deleted file keeps its space while a process holds it open. `lsof +L1` lists those."],
        answer="A process still holds a deleted log file open, so the space is not freed.\n"
               "Fix, on srv: find the PID with `lsof +L1`, `kill` it, then `web start`."),
    "l3": dict(area="Linux", title="Address already in use", level=2,
        ticket="The web service on `srv` fails to start after a crash. Port 8080 answers, but with the wrong page.",
        do=["SRV web stop", "SRVD python -m http.server 8080 --directory /var/empty", "WAIT sh -c 'ss -ltn | grep -q :8080'", "SRV web start || true"],
        hints=["Read /data/web.log on srv.", "`ss -ltnp` shows which process owns the port."],
        answer="A stray process already holds port 8080.\nFix, on srv: find it with `ss -ltnp`, `kill` that PID, then `web start`."),
    # ---------------------------------------------------------------- Cloud / Terraform
    "t1": dict(area="Cloud (Terraform)", title="Build it from code", level=1,
        ticket="Create the team-a namespace, quota and default limits with Terraform. In terraform/k8s-local run init, plan and apply. Read the plan before you type yes.",
        hints=["`terraform plan` should say 3 to add.", "`terraform state list` shows what Terraform thinks it owns."],
        answer="cd terraform/k8s-local && terraform init && terraform plan && terraform apply"),
    "t2": dict(area="Cloud (Terraform)", title="Someone changed it by hand", level=2, needs="t1",
        ticket="The team-a quota no longer matches the code. Find the difference with Terraform and put it back. Do not use kubectl to fix it.",
        do=["KA patch resourcequota/team-a -n team-a --type=merge -p '{\"spec\":{\"hard\":{\"pods\":\"500\"}}}'"],
        hints=["`terraform plan` refreshes the real state first. What does the ~ line say?"],
        answer="This is drift. `terraform plan` shows pods 500 -> 5, and `terraform apply` restores it."),
    "t3": dict(area="Cloud (Terraform)", title="Private S3 bucket on a fake AWS", level=2,
        ticket="Apply your own cloud-baseline S3 module against the local AWS emulator. In terraform/aws-local run init, plan and apply.",
        do=["MOTO"],
        hints=["The provider block sends every call to 127.0.0.1:5566, so nothing reaches real AWS.", "Plan still shows a change after apply? Read which field it is, then apply again.", "The first `terraform init` downloads a large provider. Let it finish. The apply itself takes a minute or two, because the provider re-reads the lifecycle rules until they settle."],
        answer="cd terraform/aws-local && terraform init && terraform apply. The next plan shows missing tags, because the emulator ignores\n"
               "tags while it creates a bucket: apply once more. `terraform destroy` stops at the log bucket, which already holds logs.\n"
               "The module refuses to delete those on purpose. `cloudlab down` throws the whole emulator away."),
}

# Faults written by another model (see AUTHOR.md). Each one was proven to break the lab and to be fixable.
_blind = Path(__file__).with_name("blind.json")
if _blind.exists():
    for _id, _x in json.loads(_blind.read_text()).items():
        DRILLS[_id] = dict(area=_x["area"], title=_x["title"], level=3, ticket=_x["ticket"], do=_x["break"], fix=_x["fix"],
                           hints=["No hints: another model wrote this one."], answer=f"{_x['cause']}\nFix: {'; '.join(_x['fix'])}")
