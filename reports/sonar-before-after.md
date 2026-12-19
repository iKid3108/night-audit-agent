# Quality before / after

## Deterministic audit (agent/audit.py) — verified locally
- Before (main @ initial commit): 5 findings, weighted score **23**
  (EVAL001 high, EXC001 medium, TODO001 low, TEST001 medium, DEP001 medium)
- After PR #1 merged: 0 findings, score **0**, 4 unittest tests PASS

## SonarCloud
- `sonar-project.properties` is committed (project
  `iKid3108_night-audit-agent`, org `ikid3108`).
- Workflow template: `docs/sonar-workflow.yml` (the push token lacks
  GitHub `workflow` scope, so it cannot be installed under
  `.github/workflows/` from here — copy it there once scope is granted).
- Scan requires a `SONAR_TOKEN` repo secret from sonarcloud.io
  (free for public repos; needs the owner's GitHub login — pending).
- Once the token is set, the quality gate must pass on `main` before
  submit; results will be pasted here.
