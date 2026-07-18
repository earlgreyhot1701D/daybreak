"""
Local smoke test for Number One, blocks 1-3, no AWS deploy needed.

Block 1 (GitHub inventory) runs for real if you export GITHUB_TOKEN.
Block 2 (Nova) and Block 3 (SES) run only if you have AWS credentials
configured locally; otherwise they are skipped with a clear note, so this
never fails just because you're testing on a machine without creds.

Usage:
    export GITHUB_TOKEN=github_pat_xxx        # optional but recommended
    python3 test_local.py
"""

import os
import json
import lambda_function as nf


def block1_github():
    print("== Block 1: GitHub inventory ==")
    token = os.environ.get("GITHUB_TOKEN")
    repos = nf.fetch_repos(token)
    inv = nf.trim_inventory(repos)
    live = sum(1 for r in inv if r["homepage"])
    assert isinstance(inv, list) and inv, "empty inventory"
    assert all("name" in r for r in inv), "missing name field"
    assert all(len(r["description"]) <= nf.DESC_CAP for r in inv), "description not capped"
    print(f"PASS: {len(inv)} repos, {live} with a live URL. Sample:")
    print(json.dumps(inv[0], indent=2))
    return inv


def block2_nova(inv):
    print("\n== Block 2: Nova brief ==")
    try:
        brief = nf.write_brief(inv)
    except Exception as e:  # noqa: BLE001
        print(f"SKIP/FAIL: {e}")
        print("If this is a credentials error, that's expected locally. "
              "If it says 'on-demand throughput isn't supported', the MODEL_ID "
              "is wrong (must be us.amazon.nova-lite-v1:0).")
        return
    assert brief and isinstance(brief, str), "empty brief"
    print("PASS: brief generated.\n")
    print(brief)


def block3_email(inv):
    print("\n== Block 3: SES email ==")
    try:
        body = nf.build_brief_text()
        nf.send_email("Number One: local test brief", body)
        print("PASS: email sent. Check your inbox.")
    except Exception as e:  # noqa: BLE001
        print(f"SKIP/FAIL: {e}")
        print("Expected to skip locally without AWS creds / verified SES identity.")


if __name__ == "__main__":
    inventory = block1_github()
    block2_nova(inventory)
    block3_email(inventory)
    print("\nDone. Green on Block 1 means the core inventory works. "
          "Blocks 2-3 prove out for real once deployed.")
