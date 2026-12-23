---
name: github-ci
description: No public repo of mine has a failing check on its main branch.
needs: [internet]
every: 360
risk: report
timeout: 90
check: bash $SKILLS/github-ci/red.sh
evidence:
  - bash $SKILLS/github-ci/red.sh why
fixes: {}
---

# GitHub checks

Say which repo, which workflow and which step failed, and the error in one line. Then say whether it looks like a real bug, a flaky
test, or a changed outside service.

Reports which public repos are red, so nobody finds out before you do. Fixing code is a job for an agent in that repo, with a
pull request to review.
