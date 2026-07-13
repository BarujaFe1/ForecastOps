# Technical decisions

## 1. Baselines before complexity
We ship naive / seasonal naive / moving average / lightweight Holt-Winters.
**Why:** recruiters and operators should see evaluation discipline, not model theater.

## 2. Temporal backtesting only
Folds move forward in time; no random shuffle.
**Why:** leakage is the most common time-series interview failure mode.

## 3. Lightweight Holt-Winters in NumPy
Avoided shipping `statsmodels` on the serverless path.
**Why:** smaller deploy surface for lab demos; math remains inspectable in-repo.

## 4. Normal residual intervals that widen with horizon
Approximate, explicit, and labeled as such.
**Why:** communicating uncertainty beats false precision.

## 5. Dual delivery: API + static snapshot
GitHub Pages uses a precomputed snapshot with `forecasts_by_model`.
**Why:** public demo stays stable when Vercel Python quota/cold-start is unavailable.

## 6. Scenario math is heuristic, not stochastic optimization
Shock × coverage × simple safety stock.
**Why:** product teaches decision translation; full newsvendor solvers are out of MVP scope.

## Trade-offs accepted
- Interval calibration is not probabilistic forecasting.
- Static scenario shock is approximated client-side.
- Screenshots in README may be illustrative placeholders until UI recapture.
