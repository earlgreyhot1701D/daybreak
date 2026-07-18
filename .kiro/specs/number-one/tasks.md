# Tasks — Number One

The code and infra already exist and are verified. Author the missing support
files, verify, and later deploy. Do not rebuild lambda_function.py or template.yaml.

## Group 1 — file authoring (Autopilot runs these with no approval; never stalls)

- [ ] T1. Author test_number_one.py: unit tests for trim_inventory only, using a
      hardcoded mock repo list. Assert description capped at 200, empty homepage
      -> None, license flattened to bool, whitelist fields present, empty input
      handled. No network, no AWS. Write the file; running it is Group 2.
      DONE WHEN: the test file exists and imports only stdlib + lambda_function.

- [ ] T2. Author WIRING.md: the go-live steps (enable Nova model access, verify
      SES email, put the SSM SecureString, sam build && sam deploy --guided,
      manual invoke, then the move-the-fire-up proof test). Short checklist,
      pull commands from DEPLOY.md.
      DONE WHEN: WIRING.md exists with those steps in order.

- [ ] T3. Author an MIT LICENSE file (owner: L. Cordero).
      DONE WHEN: LICENSE exists.

- [ ] T4. Read-only sanity: confirm the root files are present and .gitignore
      still blocks secrets. Report the list.
      DONE WHEN: list reported, .gitignore intact.

## Group 2 — verification commands (Phase 1: run if allowlisted, else defer)

- [ ] T5. `python -m py_compile lambda_function.py test_local.py test_number_one.py`
- [ ] T6. `python -m pytest -q` (or `python -m unittest`) for test_number_one.py.
- [ ] T7. `sam validate --lint` if the SAM CLI exists; else skip and note it.
- [ ] T8. `git init && git add -A && git status`; write COMMIT_MSG.txt. Stage only.

## Group 3 — go-live (Phase 2 ONLY, after the human says go and provides creds)
Deploy per WIRING.md: sam build && sam deploy --guided, then manual invoke, then
the schedule proof test. Expected and authorized once the human unlocks it.

## Out of scope (leave as STUBs): uptime checks, showcase scraping, README PRs,
## DynamoDB history.
