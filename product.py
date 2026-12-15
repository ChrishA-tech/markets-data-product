"""Markets data product prototype with product metrics and quality gates.

Live source: Frankfurter API, ECB reference exchange rates,
 fetched at run time with a timeout.
Live data only: if the fetch fails the report fails loudly, there is
no fallback dataset. No markets employment or vendor access is claimed.
"""
import json
import math
import statistics
import urllib.request
from datetime import date, datetime, timezone

SERIES = {
    "USD": "GBP to USD ECB reference rate",
    "EUR": "GBP to EUR ECB reference rate",
    "JPY": "GBP to JPY ECB reference rate",
}
FX_URL = "https://api.frankfurter.app/{start}..{end}?from=GBP&to={series}"


class ProductError(ValueError):
    pass



def fetch_series(series, timeout=30, opener=None):
    if series not in SERIES:
        raise ProductError("unknown series")
    end = date.today().isoformat()
    start = date.today().replace(year=date.today().year - 2).isoformat()
    url = FX_URL.format(start=start, end=end, series=series)
    request = urllib.request.Request(url, headers={"User-Agent": "markets-data-product/0.1"})
    open_fn = opener or urllib.request.urlopen
    last_exc = None
    for _attempt in range(2):
        try:
            with open_fn(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            break
        except Exception as exc:
            last_exc = exc
    else:
        raise last_exc
    rows = [{"date": day, "value": rates[series]}
            for day, rates in sorted(payload.get("rates", {}).items())
            if series in rates]
    if not rows:
        raise ProductError("no live rows for " + series)
    return rows


def quality_checks(rows, today=None):
    today = today or date.today()
    values = [r["value"] for r in rows]
    dates = [datetime.strptime(r["date"], "%Y-%m-%d").date() for r in rows]
    gaps = [(dates[i + 1] - dates[i]).days for i in range(len(dates) - 1)]
    duplicates = len(dates) - len(set(dates))
    non_finite = sum(1 for v in values if not math.isfinite(v))
    stale_days = (today - dates[-1]).days
    return {
        "rows": len(rows),
        "latest_date": rows[-1]["date"],
        "latest_value": rows[-1]["value"],
        "stale_days": stale_days,
        "duplicate_dates": duplicates,
        "non_finite": non_finite,
        "max_gap_days": max(gaps) if gaps else 0,
        "completeness": round(1 - duplicates / max(len(rows), 1), 4),
    }


def anomaly_flags(rows, window=12, z_limit=2.5):
    values = [r["value"] for r in rows]
    flags = []
    for i in range(window, len(values)):
        history = values[i - window:i]
        mean = statistics.mean(history)
        sd = statistics.pstdev(history)
        if sd == 0:
            continue
        z = (values[i] - mean) / sd
        if abs(z) >= z_limit:
            flags.append({"date": rows[i]["date"], "value": values[i], "z": round(z, 2)})
    return flags


def experiment_sample_size(baseline_rate, min_detectable_effect, power_z=0.84, alpha_z=1.96):
    if not 0 < baseline_rate < 1:
        raise ProductError("baseline rate must be between 0 and 1")
    if min_detectable_effect <= 0:
        raise ProductError("effect must be positive")
    p = baseline_rate
    variance = 2 * p * (1 - p)
    n = ((alpha_z + power_z) ** 2) * variance / (min_detectable_effect ** 2)
    return math.ceil(n)


def build_report(live=True, timeout=30):
    retrieved = datetime.now(timezone.utc).isoformat()
    source = "live Frankfurter ECB reference rates fetch"
    grouped = {}
    errors = {}
    if live:
        for series in SERIES:
            try:
                grouped[series] = fetch_series(series, timeout=timeout)
            except Exception as exc:  # recorded per series, never hidden
                errors[series] = type(exc).__name__
    if errors:
        raise ProductError("live fetch failed, no fallback data: " + ", ".join(errors))
    series_report = {}
    for series, rows in grouped.items():
        series_report[series] = {
            "label": SERIES.get(series, series),
            "quality": quality_checks(rows),
            "anomalies_last_window": anomaly_flags(rows)[-5:],
        }
    return {
        "product": "markets data product prototype",
        "source": source,
        "retrieved_at_utc": retrieved,
        "fetch_errors": errors,
        "series": series_report,
        "product_metrics": {
            "north_star": "weekly users who open a series brief and act on a flagged change",
            "input_metrics": ["freshness within 45 days", "completeness", "anomaly precision reviewed by users"],
            "guardrail_metrics": ["stale data shown without warning", "stale series presented as current"],
        },
        "experiment_example": {
            "question": "Does an anomaly banner lift brief opens?",
            "baseline_rate": 0.10,
            "min_detectable_effect": 0.02,
            "sample_size_per_arm": experiment_sample_size(0.10, 0.02),
            "note": "estimate from normal approximation",
        },
        "limitations": [
            "ECB reference rates are daily fixings, not intraday tradable prices",
            "No vendor entitlement, exchange feed or markets employment is claimed",
            "Report fails loudly when live fetch fails, no fallback data",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(build_report(), indent=2))
