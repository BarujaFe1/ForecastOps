# Implementation Baseline — ForecastOps Decision Engine

> Written at execution start of the Decision Engine change. Evidence-based: every fact
> below was revalidated against the live repo before any code was written.

## Preflight record

| Item | Value |
|---|---|
| BASELINE_HEAD | `e3cc853998faef7d12aadee0200af798335f1c1b` (matches context pack exactly — no drift) |
| BASELINE_BRANCH | `main` |
| WORKING_TREE | clean at clone |
| REMOTE | `https://github.com/BarujaFe1/ForecastOps.git` |
| UNMERGED_WORK_FOUND | `chore/portfolio-quality-pass` @ `c685af7` (1 ahead / 3 behind `main`, diverged) |
| CURRENT_DEPLOY | GitHub Pages, branch `gh-pages` @ `4030b70`, https://barujafe1.github.io/ForecastOps/ (canonical demo). `vercel.json` + `api/index.py` exist as future Vercel wiring; not the canonical demo. |
| BASELINE_TESTS | `apps/api/tests/test_api.py` on `main`; recovered suite adds 8 unit tests in `test_forecasting.py` → 14 total passing |

## Current architecture (as observed)

Monorepo:

- **API** (`apps/api`, Python 3.12): FastAPI + pydantic v2.
  - `app/services/forecasting.py` — everything lives here today:
    - models: `naive`, `seasonal_naive`, `moving_average`, custom additive
      Holt-Winters (NumPy only, no statsmodels);
    - `_backtest`: walk-forward folds from series end (`folds=4`), MAE/MAPE/RMSE +
      interval coverage out-of-sample;
    - `_interval`: normal approximation widened with horizon;
    - `run_scenario`: deterministic newsvendor-ish order suggestion with service-level z-buffer;
    - `compare_models`: backtests all four baselines at horizon 14.
  - `app/services/demo_data.py` — loads synthetic 365-day CSV seed.
  - `app/models/schemas.py` — pydantic request/response schemas.
  - Routes: `/api/demo`, `/api/forecast`, `/api/models/compare`, `/api/scenario`,
    `/api/methodology`, health.
- **Web** (`apps/web`, Next.js 15 / React 19 / TS / Recharts):
  - single client page (`app/page.tsx`) with panels: dataset, cockpit, model
    comparison table, scenario simulator, action plan;
  - `lib/api.ts` talks to FastAPI and **falls back to a static snapshot**
    (`public/demo-snapshot.json`) when the API is unreachable or
    `NEXT_PUBLIC_USE_STATIC_DEMO=1` — this is what powers GitHub Pages.
- **Data**: `data/seed/daily_sales_demo.csv` (synthetic, one SKU).
- **CI**: none existed on `main`. Recovered from stranded branch (pytest + ruff +
  typecheck + build).

## Recovery of stranded work

`chore/portfolio-quality-pass` was cherry-picked onto `feat/decision-engine`
(`fff9ca2`) and lint-fixed (`47ab9c8`). Conflict resolution decision: kept `main`'s
newer standardized bilingual README (the branch's README predated it); final README
rewrite happens at the publication gate phase.

Recovered: CI workflow, forecasting refactor (`MODEL_NAMES`, `_residual_std`
exports), unit tests, snapshot generator script, docs suite, root package.json,
SECURITY_NOTES.md.

## Divergences from PROJECT_CONTEXT_PACK and adaptations

The pack is a specification, not a mirror. Paths adapted to real conventions,
contracts preserved:

| Pack target | Repo reality | Adaptation |
|---|---|---|
| `apps/api/app/services/backtest.py` | inline `_backtest()` inside `forecasting.py` | extract to `services/backtest.py`; public API unchanged |
| `apps/api/app/services/uncertainty.py` | `_interval()` normal approx inside `forecasting.py` | extract + add empirical quantile intervals & pinball loss |
| `apps/api/app/services/inventory.py` | newsvendor heuristic inside `run_scenario()` | extract into full simulator; keep `run_scenario` behavior for existing endpoint |
| `apps/api/app/services/decision_score.py` | does not exist | new module |
| `apps/api/app/schemas/decision.py` | convention is `app/models/schemas.py` | new schemas go to `app/models/decision.py` (existing convention) |
| `.github/workflows/ci.yml` update | no CI existed | recover + extend |
| `data/policies/default.yml` | no policy concept yet | new; loader validates via pydantic |
| `apps/web/app/decision/` | single-page app | new route `/decision` + components; home page preserved |
| statsmodels "if justified" | lightweight NumPy Holt-Winters works | not justified — no new heavy dep |
| canonical policy YAML | has no shelf-life field but defines `waste_cost_per_unit` | waste = expiry-based; `shelf_life_days` added to schema as documented extension |

## Risks

- **P0** Golden counterexample inversion may need fixture tuning → offline param
  search, freeze seed+params, assert exact expected ordering in tests; if built-in
  models cannot invert cleanly, register two named scenario variants derived from
  existing baselines.
- **P0** Cherry-pick conflicts → resolved during Phase 0 while tree is small.
- **P1** MASE edge cases on short history → guardrails with clear errors.
- **P1** Pages publish automation permissions → fallback to current manual
  gh-pages push process.
- **P2** New dep `pyyaml` (BSD) for policy loading.

## Plan of record

Phases 0–10 per approved plan; TDD per behavior; small conventional commits;
CI green required on every push; human gates: merge, production deploy actions
outside established Pages flow.
