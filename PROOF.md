# Daybreak -- Autonomous Run Proof

## What is Daybreak?

An always-on portfolio brief agent. Once a day it inventories the owner's public
GitHub repos, has Amazon Nova Lite write a prioritized brief, and emails it.
Zero human interaction after deploy. Read-only. It reports, you decide.

## Architecture

```
EventBridge Scheduler (daily 6 AM PT)
        |
        v
  AWS Lambda "daybreak" (python3.13, arm64, zero deps)
        |
        +---> SSM SecureString (GitHub PAT, optional)
        +---> GitHub API (fetch public repos)
        +---> Amazon Bedrock Converse (Nova Lite, inference profile us.amazon.nova-lite-v1:0)
        +---> Amazon SES (send brief to verified address)
```

Single file (`lambda_function.py`), single SAM template, no third-party packages.

---

## Proof of Autonomous Fire (Daybreak -- production name)

| Field | Value |
|-------|-------|
| Date | July 17, 2026 |
| Scheduled time | 8:07 PM America/Los_Angeles |
| CloudWatch log group | /aws/lambda/daybreak |
| Log stream | 2026/07/18/[$LATEST]a6a69972ada14759bf8460a0b70e9d93 |
| Request ID | 786a5aed-d49f-4f81-8e42-3b5c784df843 |
| UTC timestamp | 2026-07-18T03:07:44.713Z |
| Duration | 4,480 ms |
| Memory used | 101 MB / 256 MB |
| Repos fetched | 49 |
| Stats | 20 declared live URL, 0 archived, 35 quiet 90d+, 20 missing license, 20 open issues across 2 repos |
| Result | "Brief sent." -- email landed in inbox |

## CloudWatch Log -- Daybreak autonomous fire (verbatim)

```
INIT_START Runtime Version: python:3.13.mainlinev2.v18
START RequestId: 786a5aed-d49f-4f81-8e42-3b5c784df843 Version: $LATEST
[INFO]  Found credentials in environment variables.
[WARNING] No GitHub token available (ParameterNotFound). Falling back to unauthenticated.
[INFO]  Fetched 49 repos for earlgreyhot1701d. Stats: {'total': 49, 'declared_live_url': 20, 'archived': 0, 'quiet_90d': 35, 'missing_license': 20, 'repos_with_open_issues': 2, 'open_issues_total': 20}
[INFO]  Brief sent.
END RequestId: 786a5aed-d49f-4f81-8e42-3b5c784df843
REPORT Duration: 4480.05 ms  Billed Duration: 4806 ms  Memory: 101 MB  Init: 325.36 ms
```

## Sample Email Brief (Daybreak)

```
Daybreak portfolio scan: 49 repos
Declared live URL: 20   Quiet 90d+: 35   Archived: 0   No license: 20   Open issues: 20 across 2 repos
============================================================

Of the 49 repositories, 20 declare a live URL, 35 have been quiet for over
90 days, none are archived, and 20 lack a license.

Prioritized actions:

1. Add a README to "north-star" to provide more context and usage instructions for users.
2. Ship the homepage for "justicia-clew" to make the live demo accessible to users.
3. Close stale issues in "metis-clew" to keep the repository clean and up-to-date.
```

---

## Earlier runs (under previous "number-one" stack name)

### Run 1 -- baseline (7:15 PM)

| Field | Value |
|-------|-------|
| Log group | /aws/lambda/number-one |
| Log stream | 2026/07/18/[$LATEST]77b5051f5f244e2d8a00d25f20d9518b |
| Request ID | b46a5ae1-a47d-4768-963f-7f7d3bf20a9d |
| UTC timestamp | 2026-07-18T02:15:23.784Z |
| Duration | 4,022 ms |
| Result | Brief sent, 49 repos |

### Run 2 -- enhanced stats (7:30 PM)

| Field | Value |
|-------|-------|
| Log stream | 2026/07/18/[$LATEST]24e6c61247cc47d0874683cc2b2b6ffc |
| Request ID | 7b6a5ae5-28a8-4579-a4ad-6a543a04e8c6 |
| UTC timestamp | 2026-07-18T02:30:23.750Z |
| Duration | 3,515 ms |
| Result | Brief sent, stats confirmed |

### Run 3 -- relabeled open-issues (7:37 PM)

| Field | Value |
|-------|-------|
| Log stream | 2026/07/18/[$LATEST]1483ccc210c34eb39cebeb5916bc92d7 |
| Request ID | 3b6a5ae6-cc66-49d9-a4c5-aab4a145ab3f |
| UTC timestamp | 2026-07-18T02:37:23.704Z |
| Duration | 3,772 ms |
| Result | Brief sent, corrected stat labels |

---

## What this proves

1. EventBridge Scheduler triggered the Lambda with zero human intervention (4 fires total).
2. The Lambda fetched 49 public repos from GitHub (unauthenticated, no token needed).
3. The stats header in the email confirms enhanced code is running.
4. Amazon Nova Lite (Bedrock Converse API, inference profile `us.amazon.nova-lite-v1:0`) generated actionable nudges naming specific repos.
5. SES delivered the email to the verified address.
6. Total wall time under 5 seconds, cold start included.
7. Iterative deployment proven: code updated and redeployed 3 times, each fire confirmed the new version.
8. Rename from "number-one" to "daybreak" completed cleanly (old stack deleted, new stack created).

## Stack details (current)

| Resource | Type |
|----------|------|
| daybreak | AWS::Lambda::Function |
| daybreak-daily | AWS::Scheduler::Schedule |
| daybreak-scheduler-role | AWS::IAM::Role (scheduler) |
| NumberOneFunctionRole | AWS::IAM::Role (lambda) |
| daybreak-errors | AWS::CloudWatch::Alarm |

Region: us-east-1. Account: <redacted>. Deployed via SAM CLI.

## Tech stack

- Python 3.13 (stdlib only, zero pip dependencies)
- AWS Lambda (arm64, 256 MB)
- Amazon Bedrock (Nova Lite via cross-region inference profile)
- Amazon SES (sandbox, sender == recipient)
- AWS SSM Parameter Store (SecureString, optional)
- EventBridge Scheduler (timezone-aware cron)
- CloudWatch Logs + Errors alarm
- SAM (IaC, single template.yaml)

## Builder

L. Cordero (@earlgreyhot1701d)
