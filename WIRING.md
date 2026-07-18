# Daybreak -- Go-Live Wiring Checklist

Run these in order. Do not skip past a FAIL.

## 1. Prove Nova responds

Amazon-provided models (Nova) are enabled by default -- no console step needed.
Just invoke:

```bash
python3 - <<'PY'
import boto3
b = boto3.client("bedrock-runtime", region_name="us-east-1")
r = b.converse(
    modelId="us.amazon.nova-lite-v1:0",
    messages=[{"role":"user","content":[{"text":"Say hi in 5 words."}]}],
    inferenceConfig={"maxTokens":50},
)
print(r["output"]["message"]["content"][0]["text"])
PY
```

PASS: prints a sentence.
FAIL `AccessDenied`: your IAM identity lacks `bedrock:InvokeModel`.

## 2. Verify SES email

```bash
aws ses verify-email-identity \
  --email-address lashara.cordero@calbrightcollege.org \
  --region us-east-1
```

Click the link in your inbox. Confirm:

```bash
aws ses list-identities --region us-east-1
```

Sandbox is fine (sender == recipient == verified).

## 3. Store GitHub token in SSM SecureString

Generate a fine-grained PAT (public repos read-only, 90-day expiry), then:

```bash
aws ssm put-parameter \
  --name "/daybreak/github-token" \
  --type "SecureString" \
  --value "github_pat_YOUR_TOKEN_HERE" \
  --region us-east-1
```

PASS: returns a Version number.

## 4. Build and deploy

```bash
sam build && sam deploy --guided
```

Accept defaults. Stack name: `daybreak`. Region: `us-east-1`.

## 5. Manual invoke (proof test)

```bash
aws lambda invoke --function-name daybreak --region us-east-1 out.json && cat out.json
```

PASS: `{"statusCode":200,"body":"sent"}` and the brief lands in your inbox.
FAIL: check CloudWatch log group `/aws/lambda/daybreak`.

## 6. Confirm the schedule fires

The EventBridge schedule (`cron(0 6 * * ? *)` America/Los_Angeles) is defined
in template.yaml. After deploy it is active. Next morning at 6 AM PT the brief
arrives. Screenshot the CloudWatch log of that first autonomous fire -- that is
your article proof.

## Kill switch

```bash
aws scheduler update-schedule --name daybreak-daily --state DISABLED --region us-east-1
```

Nothing else to unwind.
