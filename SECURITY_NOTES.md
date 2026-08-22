# SECURITY_NOTES.md

## Status
No secrets were found committed in the Git history during this quality pass.

## Local-only findings (not in Git)
- Local Vercel CLI files `.env.local` and `apps/web/.env.local` may contain short-lived `VERCEL_OIDC_TOKEN` values created by `vercel link`.
- These paths are covered by `.gitignore` (`.env*`) and must never be committed.
- Tokens of this type expire; if a token was ever pushed historically, rotate/revoke via the Vercel dashboard.

## Data handling
- Demo data is synthetic (`data/seed/daily_sales_demo.csv`).
- `data/uploads/` is ignored except `.gitkeep`.
- Do not place real customer sales, PII, or credentials in this repository.

## Responsible product scope
ForecastOps is an operational forecasting **lab**. It must not be presented as:
- production financial forecasting;
- automated purchasing / trading;
- a substitute for inventory ERP controls without human review.

## Reporting
If a secret is discovered in a remote branch, stop, rotate the credential, and scrub history before any further public demos.
