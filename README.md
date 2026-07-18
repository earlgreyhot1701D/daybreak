![Daybreak banner](docs/hero.png)

# Daybreak

An always-on AWS agent that keeps track of everything I ship so I don't have to.

*AI assisted. Human approved. Powered by NLP.*

Built for the AWS Weekend Agent Challenge, July 2026.

---

## The problem

I build fast and I build a lot. Right now that's 49 public repos. What I'm bad at is remembering the state of any of them. Which ones are live, which shipped with no README, which went quiet three months ago and quietly rotted. Until now the only way to know was to go digging, one repo at a time, which meant I mostly didn't.

## The inspiration

The AWS Weekend Agent Challenge set the shape: build an agent that runs on its own, does something useful while I'm away, and has the result waiting when I get back. The best tool is the one I never have to open.

So I wanted the review done before I even sat down. Not a dashboard I have to remember to check, not an app I have to open. A brief already in my inbox, waiting at first light. That's the name. Daybreak.

## How Daybreak solves it

Every morning at 6 AM Pacific, on its own, with no button to press, Daybreak:

- wakes on a schedule
- reads the metadata for all 49 repos in one GitHub call
- computes the hard numbers in code: how many declare a live URL, how many have gone quiet for 90+ days, how many lack a license, how many have open issues
- has Amazon Nova Lite write a short brief around those numbers, plus three specific "do something here" nudges
- emails the brief so it's waiting when I wake up

It is read-only. It reports, I decide. It never writes to my repos.

A real brief from a scheduled run:

![Daybreak portfolio brief email](docs/DaybreakPortfolioBrief.png)

```
Daybreak portfolio scan: 49 repos
Declared live URL: 20   Quiet 90d+: 35   Archived: 0   No license: 20   Open issues: 20 across 2 repos
============================================================

Of the 49 repositories, 20 declare a live URL, 35 have been quiet for over 90
days, none are archived, and 20 lack a license.

Prioritized actions:
1. Add a README to "north-star" for context and usage.
2. Ship the homepage for "justicia-clew" to make the live demo accessible.
3. Close stale issues in "metis-clew" to keep it clean.
```

### Proof it runs on its own

I proved the autonomy with a real scheduled fire, not a manual invoke. I set the EventBridge schedule to 8:07 PM, stepped away, and it triggered itself: 49 repos pulled, brief written by Nova, email delivered, about 4 seconds start to finish, with the CloudWatch timestamp to match. Once that was confirmed, I set the production schedule to 6 AM Pacific daily.

![CloudWatch log of autonomous fire](docs/cloudwatchlog.png)

Full CloudWatch logs, timestamps, and request IDs are in [PROOF.md](./PROOF.md).

## What it looks at, and what it doesn't

For each repo, Daybreak reads GitHub metadata: name, last push date, whether a license exists, open-issue count, star count, archived flag, repo size, a short description, and the homepage field. It reduces each repo to just those whitelisted fields before anything reaches the model. The counts are computed in Python so they can never be hallucinated. Nova writes the narrative and the nudges around those fixed numbers. Structure is deterministic, flavor is generated.

One deliberate limitation: a repo counts as live when it declares a homepage URL in its GitHub settings, not because the agent confirmed the site loads. Daybreak reports what the repos claim, not a verified uptime check. Actually pinging each URL is stubbed with implementation notes, left out of v1 on purpose to keep the first build small and honest.

## Architecture

![Daybreak architecture diagram](docs/DaybreakArchitecture.png)

```
EventBridge Scheduler ──6 AM PT daily──▶ Lambda (Python, zero deps)
                                            │
                          ┌─────────────────┼─────────────────┐
                          ▼                 ▼                 ▼
                   SSM Parameter Store  GitHub API      Bedrock Nova Lite
                   (token, SecureString)                (Converse API)
                                                              │
                                                              ▼
                                                     SES ──▶ my inbox
                          (CloudWatch logs + error alarm across the whole run)
```

Five AWS services, all Free-Tier eligible: EventBridge Scheduler, Lambda, Bedrock, SSM Parameter Store, SES, plus CloudWatch. Deployed as one AWS SAM stack.

## Deploy it yourself

See [WIRING.md](./WIRING.md) for the go-live checklist and [DEPLOY.md](./DEPLOY.md) for the full walkthrough. `sam build && sam deploy --guided` in us-east-1 (stack name `daybreak`) creates the Lambda, IAM roles, schedule, and alarm together. Everything sits in AWS Free Tier.

## Roadmap (currently stubbed)

- Uptime checks: ping each live URL to confirm it actually loads
- Netlify showcase diffing: catch shipped work that never made it to GitHub
- Auto-drafted README pull requests for the top nudge
- Day-over-day history so the brief can say "3 repos went quiet since last week"

## Built with

Claude for the architecture and PRD, Kiro for the spec-driven build, Amazon Nova for the reasoning. PRD-first, with MUST / STUB / NEVER labels and a block-by-block build gated by pass/fail checkpoints.

## License

MIT. See [LICENSE](./LICENSE).

---

*AI Assisted. Human Reviewed. Powered by NLP.*
