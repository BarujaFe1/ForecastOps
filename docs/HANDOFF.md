# ForecastOps — Handoff

**Branch:** `chore/portfolio-quality-pass`  
**Date:** 2026-07-13  
**Owner:** Felipe Alirio Baruja (portfolio quality pass)

---

## What was found

- Solid MVP thesis (uncertainty + temporal evaluation + inventory scenarios).
- API smoke tests green; web typecheck/build green before changes.
- Static demo lied about model changes (same curve, different label).
- Fan chart interval band was visually incorrect.
- Interval residual scale ignored the selected model.
- No engine unit tests, no CI.
- Local Vercel OIDC tokens present in gitignored `.env.local` files.
- Aggressive `.env*` ignore rule risked hiding examples.

**Pre-pass score:** ~7.2/10

---

## What was fixed / improved

| Area | Change |
|---|---|
| Forecasting | Model-aware residual std; clearer seasonal naive |
| Static demo | Snapshot now stores `forecasts_by_model` |
| Chart | Proper stacked confidence band |
| UX | Sticky nav, skeletons, insight on best MAE, shock commit UX, methodology panel, a11y focus |
| Tests | `tests/test_forecasting.py` (8 cases) → **14 total pytest** |
| CI | `.github/workflows/ci.yml` |
| Docs | AUDIT, ARCHITECTURE, TECHNICAL_DECISIONS, TESTING, DEPLOYMENT, HANDOFF, SECURITY_NOTES |
| README | Portfolio-grade rewrite with caveat + interview path |
| DX | Root `package.json` scripts; snapshot generator path fix |
| Security | Documented local OIDC; tightened/allowlisted env examples |

---

## Commands run

```bash
# API
cd apps/api
pip install -r requirements.txt
pytest -q                 # 14 passed
ruff check app tests      # clean

# Snapshot
python ../../scripts/generate_demo_snapshot.py

# Web
cd apps/web
npm run typecheck         # clean
NEXT_PUBLIC_USE_STATIC_DEMO=1 npm run build   # clean
```

---

## What still remains

1. **Recapture real UI screenshots** after UX refresh (current assets are illustrative).
2. **Redeploy GitHub Pages** with the new `out/` build + updated snapshot (branch has source; Pages needs republish).
3. **Vercel dual deploy** when Hobby daily quota allows.
4. Portfolio homepage Vercel refresh if still behind Git.
5. Optional: upload CSV path (MVP still seed-first).
6. Optional: calendar/holiday regressors (roadmap).

---

## Remaining risks

- Static scenario shock is a client-side approximation.
- Interval coverage is not a calibrated probabilistic forecast.
- Deep synthetic-only demo can be undervalued if caveat is not narrated in interviews.

---

## Portfolio suggestions

- Keep ForecastOps in **Lab** until screenshots are real and Pages is refreshed.
- Interview story: “evaluation before model worship.”
- Pair with FilaViva (simulation) and CausalForge (causal claims) as an ops-analytics trilogy.

---

## Suggested commit message

```text
chore: improve portfolio quality, docs, tests and stability
```

## Next steps (for Felipe)

1. Review this branch PR.
2. Republish `gh-pages` from `apps/web/out`.
3. When Vercel quota resets, deploy `forecastops` + `forecastops-api`.
4. Capture 3 real screenshots into `assets/screenshots/`.
