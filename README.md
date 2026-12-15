# Markets Data Product

A markets data product prototype: live ECB reference exchange rates,
data quality gates, anomaly flags, product metrics and an experiment
design, with a full product specification.

## Live data only

| Item | Detail |
|---|---|
| Source | Frankfurter API, ECB reference exchange rates |
| Series | GBP to USD, GBP to EUR, GBP to JPY, daily, two years |
| Retrieval | Fetched live at run time, timestamp in every report |
| Fallback | None. If the live fetch fails, the report fails loudly |

No synthetic or generated market data anywhere. Unit test fixtures are
tiny, test-only and never presented as project data.

## What it does

- `product.py` fetches live rates, runs quality checks (rows, freshness,
  duplicate dates, non-finite values, maximum gap, completeness),
  flags anomalies with a rolling z-score, and emits a JSON report with
  product metrics and an experiment sample-size estimate.
- `docs/product-spec.md` holds user stories, acceptance criteria,
  build, adapt or leverage assessment, metrics tree and roadmap.

## Verified results, 15 Dec 2026

Live fetch retrieved 2026-12-15, latest observation 2026-12-14.

| Series | Rows | Latest value | Stale days | Duplicates | Completeness |
|---|---:|---:|---:|---:|---:|
| GBP to USD | 510 | 1.2873 | 1 | 0 | 1.0 |
| GBP to EUR | 510 | 1.1971 | 1 | 0 | 1.0 |
| GBP to JPY | 510 | 208.37 | 1 | 0 | 1.0 |

| Check | Result |
|---|---|
| Tests | 6 passed, including a live fetch integration test |
| Coverage | 89% |
| Experiment estimate | 3,528 users per arm to detect a 2 point lift on a 10% baseline, normal approximation estimate |

Values move daily. Re-run `python3 product.py` for current numbers.

## Run

```bash
python3 product.py
python3 -m unittest discover -s tests
```

No installs needed. Standard library only.

## Error handling and error analysis

- Live fetch failure raises a clear error naming the series. There is
  no fallback dataset to hide behind.
- Unknown series and invalid experiment inputs raise typed errors.
- Anomaly flags use a 12 observation rolling window. On daily FX this
  flags genuine level shifts and also clusters after volatile periods,
  so flags need human review before any user-facing alert. Flag counts
  are reported, precision is not claimed without labelled outcomes.
- An earlier design used a macro data source that timed out repeatedly
  from this environment. The source was changed to ECB reference rates
  rather than faking the data. That decision is recorded here plainly.

## Limitations

- ECB reference rates are daily fixings, not intraday tradable prices.
- No vendor entitlement, exchange feed or markets employment is claimed.
- Product metrics are a design, not measured user behaviour.

## Licence

MIT. See LICENSE.
