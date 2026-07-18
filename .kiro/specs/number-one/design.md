# Design — Number One

Trigger: EventBridge Scheduler, daily 6:00 AM America/Los_Angeles.
Compute: one Lambda (python3.13, arm64), zero third-party deps.
Reasoning: Bedrock Converse, modelId us.amazon.nova-lite-v1:0.
Delivery: SES SendEmail (sandbox is fine; sender == recipient == verified).
Secret: SSM SecureString /number-one/github-token, read at runtime.
Observability: CloudWatch Logs + an Errors>=1 alarm.
Infra: single SAM template.yaml. IAM least-privilege; Bedrock statement lists the
inference profile plus the foundation model in us-east-1/2 and us-west-2.

Data flow: Scheduler -> Lambda -> [SSM token, GitHub API, Bedrock Nova] -> SES -> inbox

Code already implements this: get_github_token, fetch_repos, trim_inventory,
write_brief, send_email, build_brief_text, lambda_handler. Do not rewrite it.
