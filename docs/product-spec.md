# Product specification - markets data brief

## Problem

Analysts and product teams check reference rates and macro context in
several places, with no shared view of freshness, quality or what
changed. Stale or wrong data reaches decisions quietly.

## Users

- Product managers shaping data features who need trustworthy inputs.
- Analysts preparing a daily brief for business teams.
- Support teams answering why a number moved.

## User stories and acceptance criteria

| Story | Acceptance criteria |
|---|---|
| As an analyst, I see the latest rate with its observation date | Every value shows source, observation date and retrieval time |
| As an analyst, I am warned when data is stale | Freshness check flags series older than the agreed window |
| As a product manager, I see what changed unusually | Anomaly flags list date, value and z-score for review |
| As a support user, I can trust there is no hidden fallback | Live fetch failure is loud, never replaced with old or invented data |

## Build, adapt or leverage

| Option | Assessment |
|---|---|
| Build on a public reference-rate API | Chosen for the prototype. Free, live, no entitlement risk |
| Adapt an existing internal data platform | Right long-term answer inside a large group, needs platform team agreement |
| Leverage a vendor terminal feed | Needed for intraday or licensed data, cost and entitlement review required |

## Metrics tree

- North star: weekly users who open a series brief and act on a flagged
  change.
- Input metrics: freshness within window, completeness, anomaly
  precision reviewed by users, brief open rate.
- Guardrail metrics: stale data shown without warning, fetch failure
  rate, time from observation to brief.

## Experiment design

Question: does an anomaly banner lift brief opens? Baseline open rate
10%, minimum detectable effect 2 percentage points, estimated sample
3,528 users per arm by normal approximation. Randomise at user level,
run at least two full weeks to cover weekday patterns, guardrail on
unsubscribe and support contacts.

## Roadmap

1. Daily brief on live reference rates with quality gates. Done here.
2. User-reviewed anomaly precision loop to tune flag thresholds.
3. Entitled intraday source behind the same quality gates, subject to
   licensing review.
4. Shared platform capabilities so other teams reuse freshness and
   anomaly checks instead of rebuilding them.

## Honest limits

This specification is product design work on live public data. It does
not claim a product manager title or markets employment.
