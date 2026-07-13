# ForecastOps — Audit Report

**Date:** 2026-07-13  
**Branch:** `chore/portfolio-quality-pass`  
**Auditor focus:** portfolio quality, forecasting correctness, DX, security, UX

---

## Executive summary

ForecastOps is a credible **operational forecasting lab**: FastAPI baselines + temporal backtesting + Next.js cockpit + synthetic demo. The product thesis is strong for interviews (uncertainty, evaluation before model worship, inventory what-ifs).

Current gaps are mostly **product polish and honesty under static demo**, not a broken core. API tests pass; web typecheck/build pass. The public GitHub Pages demo works via snapshot mode.

**Current score: 7.2 / 10** (pre-pass baseline)  
**Post-pass target / estimated: 8.6 / 10** after honesty fixes, tests, CI, UX and docs.

---

## Stack (verified)

| Layer | Tech |
|---|---|
| Web | Next.js 15, React 19, TypeScript, Recharts |
| API | FastAPI, Pydantic v2, Pandas, NumPy |
| Forecast | Naive, seasonal naive, MA, lightweight Holt-Winters |
| Demo | Synthetic CSV (365 days) + static snapshot |
| Deploy | GitHub Pages (live) + Vercel scaffolding |

---

## Main risks

1. **Static demo honesty:** changing the model label in snapshot mode did not recompute the curve (misleading).
2. **Fan chart rendering:** confidence band via stacked Areas was visually incorrect.
3. **Local secrets:** Vercel OIDC tokens in local `.env.local` (gitignored) — documented in `SECURITY_NOTES.md`.
4. **`.gitignore` overreach:** trailing `.env*` could hide intended examples if not force-added.
5. **Thin test surface:** API smoke tests only; engine math untested.
6. **No CI:** regressions could land unnoticed.
7. **UX:** single long page, weak loading/empty states, limited methodology in-product.

---

## Bugs found

| ID | Severity | Issue | Status |
|---|---|---|---|
| B1 | High | Static mode returned same forecast for every model name | Fixed this pass |
| B2 | High | Interval fan chart band geometry wrong | Fixed this pass |
| B3 | Med | Residual std for intervals ignored selected model | Fixed this pass |
| B4 | Med | Scenario shock input fired on every keystroke without debounce/commit | Fixed this pass |
| B5 | Low | `.gitignore` `.env*` too broad | Fixed this pass |
| B6 | Low | No engine unit tests | Fixed this pass |

---

## Quick wins

- Honest multi-model snapshot for Pages demo
- Proper confidence band chart
- Loading skeleton + methodology panel + header nav
- Engine unit tests + GitHub Actions CI
- Portfolio README + architecture/deployment docs

---

## Structural improvements

- Clearer separation: forecasting service vs API vs UI
- Richer snapshot schema (`forecasts_by_model`)
- Root DX scripts (`package.json` / docs commands)
- Explicit security and responsible-use notes

---

## Execution plan

1. Fix forecasting residuals + chart + static honesty  
2. Upgrade UX/CSS and page storytelling  
3. Expand tests + CI  
4. Rewrite README + technical docs + HANDOFF  
5. Commit and push branch  

---

## Final checklist (acceptance)

- [x] Installs (venv + npm)
- [x] API pytest green
- [x] Web typecheck/build green
- [x] Live demo path documented
- [x] Secrets not committed
- [x] Docs + CI + HANDOFF
- [x] Portfolio narrative strengthened
