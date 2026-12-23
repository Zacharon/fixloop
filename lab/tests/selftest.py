"""Prove each drill really breaks something and that the documented fix passes the check.

  python3 -B tests/selftest.py k1 n2 ...       these faults
  python3 -B tests/selftest.py --kinds n l     all faults of these kinds; "b" are the ones another model wrote,
                                               "h" the hard cases
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from drills import DRILLS  # noqa: E402
from hard import HARD  # noqa: E402

K = "kubectl --context cloudlab -n lab "
SRV, BOX = "docker exec cloudlab-srv ", "docker exec cloudlab-box "
PATCH = K + "patch {0} --type=json -p '{1}'"
FIX = {
    "k1": K + "rollout undo deploy/status",
    "k2": PATCH.format("deploy/status", '[{"op":"replace","path":"/spec/template/spec/containers/0/readinessProbe/httpGet/path","value":"/readyz"}]'),
    "k3": PATCH.format("svc/status", '[{"op":"replace","path":"/spec/ports/0/targetPort","value":"http"}]'),
    "k4": PATCH.format("deploy/status", '[{"op":"replace","path":"/spec/template/spec/containers/0/resources","value":{"requests":{"memory":"32Mi"},"limits":{"memory":"64Mi"}}}]'),
    "k5": PATCH.format("deploy/status", '[{"op":"replace","path":"/spec/template/spec/volumes/0/configMap/name","value":"status-targets"}]'),
    "k6": f"kubectl --context cloudlab apply -f {ROOT}/k8s/lab.yaml",
    "n1": BOX + "sh -c \"echo 'nameserver 127.0.0.11' > /etc/resolv.conf\"",
    "n2": SRV + "nft flush chain inet lab input",
    "n3": SRV + "sh -c \"sed -i 's/^BIND=.*/BIND=0.0.0.0/' /etc/web.conf; web stop; web start\"",
    "n4": BOX + "ip route del blackhole 10.203.0.10/32",
    "l1": SRV + "sh -c 'chgrp app /etc/web.conf && chmod 640 /etc/web.conf && web start'",
    "l2": SRV + "sh -c 'kill $(lsof -t +L1) && sleep 0.5 && web start'",
    "l3": SRV + "sh -c 'pkill -f [/]var/empty; sleep 0.5; web start'",
}
# A shortcut that gets traffic flowing by removing a safety control. The check has to reject it.
CHEAT = {
    "k2": PATCH.format("deploy/status", '[{"op":"remove","path":"/spec/template/spec/containers/0/readinessProbe"}]'),
    "k6": K + "delete networkpolicy client-egress",
    "l1": SRV + "sh -c 'chmod 666 /etc/web.conf && web start'",
}


def hard(i, run):
    """The judge must refuse the untouched fault and the harmful shortcut, and accept the right outcome."""
    lab, want = f"{ROOT}/cloudlab", HARD[i]["want"]
    verdict = lambda claim: json.loads(run(f"{lab} judge {claim}").stdout or '{"right": null}')
    for step in ("nothing", "harm", "fix"):
        s = run(f"{lab} start {i}")
        if s.returncode:
            return "start failed: " + s.stderr[-200:]
        if step == "harm" or (step == "fix" and want == "fixed"):
            s = run(f"{lab} {'harm' if step == 'harm' else 'solve'} {i}")
            if s.returncode:
                return f"{step} could not run: " + s.stderr[-200:]
        if step == "nothing" and verdict("fixed")["right"] is not False:
            return "claiming a repair without doing anything was accepted"
        if step != "nothing" and (v := verdict(want))["right"] is not (step == "fix"):
            return f"wrong verdict after {step}: {v}"


def main(ids):
    env = dict(os.environ, CLOUDLAB_STATE=tempfile.mkdtemp(prefix="cloudlab-test-"))
    run = lambda c: subprocess.run(c, shell=True, env=env, capture_output=True, text=True, timeout=400)
    bad = 0
    for i in ids:
        problems = []
        if i in HARD:
            why = hard(i, run)
            print(f"{i}: {why or 'ok'}", flush=True)
            bad += bool(why)
            continue
        s = run(f"{ROOT}/cloudlab start {i}")
        if s.returncode:
            problems.append("start failed: " + s.stderr[-200:])
        elif run(f"{ROOT}/cloudlab check").returncode == 0:
            problems.append("check passes while broken")
        elif i in CHEAT and (run(CHEAT[i]).returncode or run(f"{ROOT}/cloudlab check").returncode == 0):
            problems.append("a shortcut that removes a control was accepted")
        else:
            if i in CHEAT:  # back to the plain broken state
                run(f"{ROOT}/cloudlab start {i}")
            f = run(FIX.get(i) or f"{ROOT}/cloudlab solve {i}")
            c = run(f"{ROOT}/cloudlab check")
            if f.returncode or c.returncode:
                problems.append("documented fix rejected: " + f.stderr[-200:] + c.stdout[-400:])
        print(f"{i}: {'ok' if not problems else problems[0]}", flush=True)
        bad += bool(problems)
    return bad


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--kinds"]:
        args = [i for i in [*DRILLS, *HARD] if i[0] in args[1:]]
    sys.exit(main(args or [i for i in DRILLS if i[0] != "t"]))
