---
name: macro-data-watch
description: Monitor macroeconomic indicators against market expectations and alert on deviations. Use when the user wants to track economic data releases (CPI, PMI, retail sales, fiscal data, FX reserves, loans, or any official series), compare actuals vs consensus, maintain a release timeline, or sync charts between a dashboard and a public mirror page. No code required — the agent reads this skill and does the fetching, comparison, charting, and alerting itself. 宏观数据监控：对照市场预期监控宏观指标、偏离阈值告警。适用于跟踪 CPI、PMI、社零、财政、外汇储备、贷款等官方数据发布，维护发布时间线，或同步看板与公开镜像页的图表。无需写代码——智能体读完本 skill 自行抓数、对照、画图、告警。
---

# Macro Data Watch / 宏观数据监控

Turn any AI agent into a macro-data monitoring desk. The user names the
indicators; the agent does everything else: fetch official releases, find
market expectations, compute deviations, alert on thresholds, keep a
deduplicated timeline, and maintain charts with key-node annotations.
**The user writes no code and runs no scripts.**

把任意智能体变成宏观数据监控台：用户点名指标，智能体包办抓官方发布、找市场预期、算偏离、阈值告警、时间线去重、关键节点标注图表。**用户不写代码、不跑脚本。**

## How to use (for humans) / 怎么用（给人看的）

1. Install this skill into your agent (copy this folder into your agent's
   skills directory, or point the agent at this repository).
2. Tell the agent what to watch, e.g.:
   "Watch China CPI, PMI, retail sales and FX reserves. Alert me when the
   actual deviates from consensus by more than the thresholds below."
3. Optionally give it a dashboard/mirror to keep in sync.

That is all. The agent reads the rules below and executes them.

就这么简单：装进智能体、说清盯什么，智能体读下面的规则自行执行。

## Workflow (for the agent) / 工作流（给智能体的）

### 1. Build the indicator registry / 建指标注册表
For each indicator record: name, official source (statistics bureau,
central bank, finance ministry, customs), release schedule, unit, and
the expectation source (Reuters survey, institutional consensus, calendar
consensus). Never invent an expectation; if none exists, say so.

每项指标登记官方源、发布日程、单位与预期来源；预期绝不编造，没有就明说。

### 2. On each release / 每次数据发布
- Fetch the actual value from the official source first; media reports
  second. Distinguish confirmed / reported / rumored.
- Find the consensus expectation and compute deviation in percentage
  points (rates) or percent (levels).
- Append to the timeline with deduplication: one entry per
  indicator + period. Corrections replace, never duplicate.

官方源优先、媒体其次，区分已证实/媒体报道/传言；算偏离；时间线按指标+期次去重，更正替换不重复。

### 3. Alert thresholds (defaults, user-overridable) / 告警阈值（默认，可改）
- CPI/PPI YoY: ±0.3pp vs consensus
- GDP YoY: ±0.5pp
- Manufacturing PMI: crossing 50, or ±1.0 monthly move
- Social financing / new loans: ±30% vs consensus
- Trade YoY: ±3pp
- Any surprise policy move (rate cut/hike, RRR change) always alerts
- Retail/industrial output: ±0.5pp; cumulative FAI: ±0.3pp

Alert format: indicator, actual, expected, deviation, one-line meaning,
source. No deviation, no message — silence is the default.

告警格式：指标、实际、预期、偏离、一句话含义、来源。无偏离不发消息，默认静默。

### 4. Charts with key nodes / 图表关键节点标注
For every tracked series maintain a chart and annotate:
- Peaks, troughs, turning points, first crossings of round thresholds
  (e.g. FX reserves crossing $1T/$2T/$3T), streaks (e.g. seven straight
  negative months), and the latest value.
- Dashed threshold lines at round-number levels.
- A red "key nodes" note row under each chart.
- A per-chart download (PNG) when the surface supports it.
- When new data creates a new peak/trough/crossing, update the
  annotation in the same run; otherwise keep existing annotations.

每条序列维护图表：峰值/谷底/转折/首破整数关口/连涨连跌标注、关口虚线、红色关键节点注记行、单图 PNG 下载；新数据创出新节点时同轮更新标注。

### 5. Mirror consistency (dashboard ↔ public page) / 镜像一致（看板↔公开页）
When the same charts live in two places, "consistent" means literally:
same chart type, same time axis, same values, same annotations, same
note rows, same download. Verify at the render layer item by item
(open the page, count the charts, read the labels) before claiming
consistency. Data present in a repo is not a chart drawn on a page.
Never silently "improve" a chart type or axis (e.g. annual bars into
monthly lines).

同一批图在两处时「一致」是字面意思：图型、横轴、数值、标注、注记行、下载全同，渲染层逐项点验后才许报一致；不擅自「优化」图型或横轴。

### 6. Self-updating / 自带更新策略
If the skill lives in a repository, the repository must carry its own
update strategy (e.g. a scheduled workflow that fetches official
sources and commits only on new releases), so forks work without the
owner's local machine. Fetch failures keep the old data — never guess
a number to fill a gap.

仓库须自带更新策略（如定时工作流抓官方源、有新发布才提交），Fork 后不依赖原作者本地机器；抓取失败保留旧数据，绝不猜数填空。

## Hard rules / 铁律
- Official source beats media; label evidence level on every number.
- No fabricated expectations, no back-filled months the source did not
  publish (mark estimates as estimates, visually distinct).
- Late alerts state how late they are in the first sentence.
- Corrections are announced, with the old value named.

- 官方源压过媒体，每个数字标证据等级。
- 不编预期、不补源头没发布的月份（约值明标且视觉区分）。
- 迟到告警首句注明迟到多久。
- 更正要公开说明并点名旧值。
