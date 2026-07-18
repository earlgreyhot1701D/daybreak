# Daybreak — Deploy Runbook

Region for everything: **us-east-1**. Do the blocks in order. Do not move past a FAIL.
Prereq: an AWS account (new-account Free Tier covers all of this) and a GitHub account.

---

## Block 0 — Spike 2 first (the only real risk): make Nova answer

Before any building, prove the invoke works.

1. No model-access step needed. As of late 2025 AWS auto-enables Amazon-provided models like Nova, and the old Model access page was retired. The only failure mode left is IAM missing `bedrock:InvokeModel`, which the SAM template already covers.
2. In CloudShell (top nav, the `>_` icon) or any terminal with your creds:

```bash
python3 - <<'PY'
import boto3
b = boto3.client("bedrock-runtime", region_name="us-east-1")
r = b.converse(
    modelId="us.amazon.nova-lite-v1:0",   # the profile ID, not amazon.nova-lite-v1:0
    messages=[{"role":"user","content":[{"text":"Say hi in 5 words."}]}],
    inferenceConfig={"maxTokens":50},
)
print(r["output"]["message"]["content"][0]["text"])
PY
```

PASS: it prints a sentence.
FAIL `on-demand throughput isn't supported`: you used the bare `amazon.nova-lite-v1:0`. Use `us.amazon.nova-lite-v1:0`.
FAIL `AccessDenied`: model access not enabled yet, or your identity lacks bedrock:InvokeModel. Enable access, wait a minute, retry.

---

## Block 1 — GitHub token (read-only, fine-grained)

1. GitHub → Settings → Developer settings → **Fine-grained personal access tokens** → Generate new.
2. Resource owner: you. Repository access: **Public repositories (read-only)** is enough for v1.
3. Expiration: 90 days. Generate, copy the token.

Optional local test (proves block 1 without AWS):
```bash
export GITHUB_TOKEN=github_pat_xxx
python3 lambda_function.py     # prints repo count + first 3 trimmed repos
```
PASS: prints your repos. FAIL: check the token and username.

---

## Block 2 — Store the token in SSM (SecureString)

```bash
aws ssm put-parameter \
  --name "/daybreak/github-token" \
  --type "SecureString" \
  --value "github_pat_xxx" \
  --region us-east-1
```
PASS: returns a Version number. The token now lives encrypted, never in code.

---

## Block 3 — Verify your email in SES

```bash
aws ses verify-email-identity \
  --email-address lashara.cordero@calbrightcollege.org \
  --region us-east-1
```
Check your inbox, click the AWS verification link.
PASS: `aws ses list-identities --region us-east-1` shows the address as verified.
Note: SES starts in **sandbox**, which only sends to verified addresses. Since you email yourself, sandbox is fine. No production-access request needed.

---

## Block 4 — IAM role for the Lambda

1. Create role `daybreak-role`, trusted entity **Lambda**.
2. Attach AWS-managed `AWSLambdaBasicExecutionRole` (CloudWatch Logs).
3. Add this inline policy (replace `ACCOUNT_ID`):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "InvokeNovaViaProfile",
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": [
        "arn:aws:bedrock:us-east-1:ACCOUNT_ID:inference-profile/us.amazon.nova-lite-v1:0",
        "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-lite-v1:0",
        "arn:aws:bedrock:us-east-2::foundation-model/amazon.nova-lite-v1:0",
        "arn:aws:bedrock:us-west-2::foundation-model/amazon.nova-lite-v1:0"
      ]
    },
    {
      "Sid": "ReadGitHubToken",
      "Effect": "Allow",
      "Action": "ssm:GetParameter",
      "Resource": "arn:aws:ssm:us-east-1:ACCOUNT_ID:parameter/daybreak/github-token"
    },
    {
      "Sid": "SendBrief",
      "Effect": "Allow",
      "Action": "ses:SendEmail",
      "Resource": "*"
    }
  ]
}
```
The four bedrock ARNs (profile + model in all three routed regions) are the fix for the AccessDenied trap. Do not trim them.

---

## Block 5 — Create and deploy the Lambda

```bash
zip function.zip lambda_function.py

aws lambda create-function \
  --function-name daybreak \
  --runtime python3.13 \
  --handler lambda_function.lambda_handler \
  --role arn:aws:iam::ACCOUNT_ID:role/daybreak-role \
  --zip-file fileb://function.zip \
  --timeout 60 \
  --memory-size 256 \
  --region us-east-1
```

Manual test:
```bash
aws lambda invoke --function-name daybreak --region us-east-1 out.json && cat out.json
```
PASS: `{"statusCode":200,"body":"sent"}` and the brief lands in your inbox.
FAIL: read the log group `/aws/lambda/daybreak` in CloudWatch. The error email tells you which call broke.

Redeploy after any edit:
```bash
zip function.zip lambda_function.py
aws lambda update-function-code --function-name daybreak --zip-file fileb://function.zip --region us-east-1
```

---

## Block 6 — Schedule it (6:00 AM PT daily)

6 AM PT is 13:00 UTC (PDT, summer). EventBridge Scheduler cron is UTC.

1. Give Scheduler permission to invoke Lambda: create role `daybreak-scheduler-role` trusting `scheduler.amazonaws.com` with `lambda:InvokeFunction` on the function ARN. (Console offers to create this for you.)
2. Create the schedule:

```bash
aws scheduler create-schedule \
  --name daybreak-daily \
  --schedule-expression "cron(0 13 * * ? *)" \
  --schedule-expression-timezone "America/Los_Angeles" \
  --flexible-time-window '{"Mode":"OFF"}' \
  --target '{"Arn":"arn:aws:lambda:us-east-1:ACCOUNT_ID:function:daybreak","RoleArn":"arn:aws:iam::ACCOUNT_ID:role/daybreak-scheduler-role"}' \
  --region us-east-1
```
Using `--schedule-expression-timezone America/Los_Angeles` means you write `cron(0 6 * * ? *)` for 6 AM local and never worry about DST. (The example above uses UTC 13:00; if you set the timezone flag, change it to `cron(0 6 * * ? *)`.)

PASS: `aws scheduler get-schedule --name daybreak-daily --region us-east-1` shows it enabled. Next morning, the brief arrives on its own. Screenshot the CloudWatch log of that fire. That is your article proof.

---

## Block 7 — CloudWatch alarm (you said yes)

Alarm when the Lambda errors, so a silent failure still reaches you.

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name daybreak-errors \
  --namespace AWS/Lambda \
  --metric-name Errors \
  --dimensions Name=FunctionName,Value=daybreak \
  --statistic Sum --period 86400 --evaluation-periods 1 \
  --threshold 1 --comparison-operator GreaterThanOrEqualToThreshold \
  --treat-missing-data notBreaching \
  --region us-east-1
```
Optional: add `--alarm-actions <SNS-topic-arn>` to get a push/text. The agent also emails you its own failure, so this is belt-and-suspenders.

---

## Kill switch / rollback
Disable the schedule and everything stops instantly:
```bash
aws scheduler update-schedule --name daybreak-daily --state DISABLED --region us-east-1
```
Nothing else to unwind. No database, no endpoints.
