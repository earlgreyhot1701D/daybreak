# Number One — Kiro Handoff (read me)

Everything Kiro needs is already in this folder. The steering rules and the spec
are real files under `.kiro/`, so you just point Kiro at the folder, tell it to
read them, and go.

## What's here
- `lambda_function.py` — the agent, written and verified.
- `template.yaml` — SAM infra, written and validated.
- `test_local.py` — local smoke test.
- `.gitignore`, `README.md`, `DEPLOY.md`, `number-one-prd.md` — support + source of truth.
- `.kiro/steering/number-one.md` — the guardrails (phase-aware).
- `.kiro/specs/number-one/` — requirements, design, tasks.

The code and infra are done. Kiro authors the few missing support files
(a unit test, WIRING.md, LICENSE), verifies, and later deploys. It does not
rebuild what's already here.

## Two phases
- **Phase 1, unattended (you're at work):** Kiro writes files and runs read/test
  checks. Deploy waits, because you're not there to hand it credentials.
- **Phase 2, go-live (you're home):** you unlock it, Kiro deploys with your AWS
  creds. No convincing needed, you paste the go-live prompt below.

## Before you start (30 seconds, this is what stalled last time)
Set the chat to **Autopilot**, then Settings → Trusted Commands, add these
read/test patterns so Kiro can verify without waiting on you:

```
python -m py_compile *
python -m pytest *
python -m unittest *
python test_local.py
sam validate*
git init*
git add *
git status*
```

Leave deploy/cloud commands off for now (`sam build*`, `sam deploy*`, `aws *`,
`cdk *`, `git push*`). You add those in Phase 2.

## Phase 1 prompt (paste in the morning)
```
Read the .kiro/ folder in this project: the steering file and the spec
(requirements, design, tasks). Follow them. We're in Phase 1, I'm away, so build
and verify only, hold deploy for when I'm back.

Do the Group 1 file-authoring tasks, then the Group 2 checks if you can run them
without asking me. If a command needs approval I haven't granted, skip it, note
"deferred", and keep going. Don't sit blocked.

When done, print a short summary: what passed, what you deferred, and anything I
should run or decide when I'm home.
```

## Phase 2 go-live prompt (paste when you're home and ready)
```
Go-live, Phase 2. My AWS credentials are configured for us-east-1 and deploying is
the goal now. Proceed without re-asking whether it's okay.

I've done the console bits (Nova model access, SES email verified, the SSM
SecureString /number-one/github-token). Then:
1. sam build && sam deploy --guided  (us-east-1)
2. aws lambda invoke --function-name number-one --region us-east-1 out.json; show out.json
3. If statusCode 200, tell me to check my inbox.
4. Walk me through the proof: set the schedule a few minutes ahead, let it fire,
   reset to cron(0 6 * * ? *).

If a step errors, show me the exact error and your best fix, then continue. Don't
git push and don't commit secrets unless I say so.
```

To let Kiro run the deploy itself, widen Trusted Commands with `sam build*`,
`sam deploy*`, and the `aws` verbs you need, or just approve each as it prompts.

## When you're home, the short version
1. Console bits (~3 min): Nova model access, `aws ses verify-email-identity`,
   `aws ssm put-parameter` for the token. See WIRING.md (Kiro writes it) or DEPLOY.md.
2. Paste the go-live prompt. Deploy, invoke, confirm the email.
3. Screenshot the schedule-fired proof.
4. Set up GitHub, push to a new public repo, put the link in your article, publish
   before Monday 1:00 PM PT.

Only real suspense is Block 0, the Nova invoke. If it throws, the fix is almost
always Nova model access not enabled yet or the wrong model id (must be
us.amazon.nova-lite-v1:0). Paste me the error and I'll pinpoint it.
