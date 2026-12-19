# Quality before / after

## Deterministic audit (agent/audit.py) — verified locally
- Before (main @ initial commit): 5 findings, weighted score **23**
  (EVAL001 high, EXC001 medium, TODO001 low, TEST001 medium, DEP001 medium)
- After PR #1 merged: 0 findings, score **0**, 4 unittest tests PASS

## SonarCloud
- `sonar-project.properties` is committed (project
  `iKid3108_night-audit-agent`, org `ikid3108`).
- Workflow installed: `.github/workflows/sonarcloud.yml`
  (commit `ba4c72f`).
- **Scan pending `SONAR_TOKEN`** repo secret from sonarcloud.io
  (free for public repos; needs the owner's GitHub login — pending).
  No Sonar scan result is claimed until the token is set and the
  workflow runs; local analysis above is the verified evidence.
