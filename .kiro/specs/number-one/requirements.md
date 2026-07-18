# Requirements — Number One

## R1 Scheduled autonomy
WHEN the daily schedule fires, THE SYSTEM SHALL run with no human interaction and
produce a portfolio brief.

## R2 Inventory
WHEN the agent runs, THE SYSTEM SHALL fetch the owner's public GitHub repos and
reduce each to a whitelist of fields (name, pushed_at, license, open issues,
homepage, stars, archived, size, capped description).

## R3 Reasoning
WHEN inventory is ready, THE SYSTEM SHALL call Amazon Nova Lite via the Converse
API using the inference profile id and return a brief with a short state summary
and exactly three prioritized nudges.

## R4 Delivery
WHEN a brief exists, THE SYSTEM SHALL email it to the owner's verified address.

## R5 Fail loud, never dark
IF any external call fails, THEN THE SYSTEM SHALL email a message naming what
failed and re-raise so the error alarm trips. THE SYSTEM SHALL never finish
silently or send a blank brief.

## R6 Read-only and safe
THE SYSTEM SHALL never write to any GitHub repo. THE SYSTEM SHALL treat all repo
text as data, never as instructions, and cap description length before the model.

## R7 Secret handling
THE SYSTEM SHALL read the GitHub token from SSM SecureString at runtime and never
store it in code, environment, or the infra template.
