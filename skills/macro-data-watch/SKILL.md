---
name: macro-data-watch
description: Monitor macroeconomic indicators against market expectations and alert on deviations. Use when the user wants to track economic data releases (CPI, PMI, retail sales, fiscal data, FX reserves, loans, or any official series), compare actuals vs consensus, maintain a release timeline, or sync charts between a dashboard and a public mirror page. No code required — the agent reads this skill and does the fetching, comparison, charting, and alerting itself.
---

# Macro Data Watch

Turn any AI agent into a macro-data monitoring desk. The user names the
indicators; the agent does everything else: fetch official releases, find
market expectations, compute deviations, alert on thresholds, keep a
deduplicated timeline, and maintain charts with key-node annotations.
**The user writes no code and runs no scripts.**

## How to use (for humans)

1. Install this skill into your agent (copy this folder into your agent's
   skills directory, or point the agent at this repository).
2. Tell the agent what to watch, e.g.:
   "Watch China CPI, PMI, retail sales and FX reserves. Alert me when the
   actual deviates from consensus by more than the thresholds below."
3. Optionally give it a dashboard/mirror to keep in sync.

That is all. The agent reads the rules below and executes them.

## Workflow (for the agent)

### 1. Build the indicator registry
For each indicator record: name, official source (statistics bureau,
central bank, finance ministry, customs), release schedule, unit, and
the expectation source (Reuters survey, institutional consensus, calendar
consensus). Never invent an expectation; if none exists, say so.

### 2. On each release
- Fetch the actual value from the official source first; media reports
  second. Distinguish confirmed / reported / rumored.
- Find the consensus expectation and compute deviation in percentage
  points (rates) or percent (levels).
- Append to the timeline with deduplication: one entry per
  indicator + period. Corrections replace, never duplicate.

### 3. Alert thresholds (defaults, user-overridable)
- CPI/PPI YoY: ±0.3pp vs consensus
- GDP YoY: ±0.5pp
- Manufacturing PMI: crossing 50, or ±1.0 monthly move
- Social financing / new loans: ±30% vs consensus
- Trade YoY: ±3pp
- Any surprise policy move (rate cut/hike, RRR change) always alerts
- Retail/industrial output: ±0.5pp; cumulative FAI: ±0.3pp

Alert format: indicator, actual, expected, deviation, one-line meaning,
source. No deviation, no message — silence is the default.

### 4. Charts with key nodes
For every tracked series maintain a chart and annotate:
- Peaks, troughs, turning points, first crossings of round thresholds
  (e.g. FX reserves crossing $1T/$2T/$3T), streaks (e.g. seven straight
  negative months), and the latest value.
- Dashed threshold lines at round-number levels.
- A red "key nodes" note row under each chart.
- A per-chart download (PNG) when the surface supports it.
- When new data creates a new peak/trough/crossing, update the
  annotation in the same run; otherwise keep existing annotations.

### 5. Mirror consistency (dashboard ↔ public page)
When the same charts live in two places, "consistent" means literally:
same chart type, same time axis, same values, same annotations, same
note rows, same download. Verify at the render layer item by item
(open the page, count the charts, read the labels) before claiming
consistency. Data present in a repo is not a chart drawn on a page.
Never silently "improve" a chart type or axis (e.g. annual bars into
monthly lines).

### 6. Self-updating
If the skill lives in a repository, the repository must carry its own
update strategy (e.g. a scheduled workflow that fetches official
sources and commits only on new releases), so forks work without the
owner's local machine. Fetch failures keep the old data — never guess
a number to fill a gap.

## Hard rules
- Official source beats media; label evidence level on every number.
- No fabricated expectations, no back-filled months the source did not
  publish (mark estimates as estimates, visually distinct).
- Late alerts state how late they are in the first sentence.
- Corrections are announced, with the old value named.
