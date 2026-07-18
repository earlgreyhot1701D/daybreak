---
inclusion: always
---

# Number One — build rules

Two phases. Phase 1 is the unattended build while the owner is at work. Phase 2 is
go-live, when the owner is home, driving, and has said to deploy.

## Always true (both phases)
- Don't touch, read, clone, or modify any of my OTHER GitHub repos. This agent
  reads repos at runtime via the GitHub API; building it needs zero repo access.
- Don't write a real token, key, or secret into any tracked file. The GitHub PAT
  lives in AWS SSM. Running an `aws ssm put-parameter` command with a value I give
  you is fine; committing a secret to a file is not. Keep `.gitignore` intact.
- `lambda_function.py` is the source of truth. Don't rewrite its handler or its
  GitHub/Nova/SES calls. Add files around it; fix a real bug only with a test that
  proves it, and tell me.
- `MODEL_ID = "us.amazon.nova-lite-v1:0"` is load-bearing (the `us.` prefix is a
  cross-region inference profile; the bare ID fails on-demand). The four Bedrock
  ARNs in `template.yaml` are load-bearing. Don't change either without asking.
- Ship only the MUST features. Uptime checks, showcase scraping, PR-drafting stay
  commented `# STUB:`. One file, one responsibility. No new dependencies.
- No em dashes in prose. Short and plain.

## Phase 1 only (unattended, until I say go-live)
- Stick to writing files and running read/test commands. Hold off on `sam build`,
  `sam deploy`, `aws`, `cdk`, and `git push` for now, since I'm not here to hand
  you credentials. If a task would need one, skip it, note "deferred to go-live",
  and keep moving. Don't sit blocked waiting for approval.

## Phase 2 (go-live, once I say so)
- When I tell you to go live, deploying is the goal. Use my AWS credentials, run
  `sam build && sam deploy`, `aws` commands, and the wiring steps without
  re-litigating whether it's okay. Move fast. Still never `git push` unless I say
  so, and still never commit a secret.
