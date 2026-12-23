"""Let moto's log-delivery check read two policy forms that AWS accepts: "Principal": "*" and a list of Resources."""
from pathlib import Path

path = Path("/moto/moto/s3/models.py")
old = '            for stmt in target_bucket_policy_json["Statement"]:\n                if (\n                    stmt.get("Principal", {}).get("Service")'
new = '''            statements = []
            for s in target_bucket_policy_json["Statement"]:
                principal = s.get("Principal")
                resources = s.get("Resource")
                for r in resources if isinstance(resources, list) else [resources]:
                    statements.append({**s, "Resource": r, "Principal": principal if isinstance(principal, dict) else {}})
            for stmt in statements:
                if (
                    stmt.get("Principal", {}).get("Service")'''
text = path.read_text()
if text.count(old) != 1:
    raise SystemExit("moto changed: check whether this fix is still needed")
path.write_text(text.replace(old, new))
