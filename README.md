# cn-macro-watch

中文宏观数据监控工具：跟踪中国关键宏观指标的发布值与市场预期，偏离阈值时告警，并维护一条可核查的时间线。

A monitoring tool for Chinese macro indicators: tracks released values against market expectations, alerts on threshold breaches, and keeps an auditable timeline.

## 为什么做这个 / Why

中文宏观数据散落在央行、统计局、财政部、海关总署等多个发布渠道，口径复杂（累计值 vs 单月值、同比 vs 环比），市场预期又分散在各家机构调研里。本工具把三件事做成流水线：

1. **指标注册表**：每个指标登记发布机构、频率、口径说明与告警阈值；
2. **预期对照**：实际值 vs 预期值，偏离超过阈值（默认 ±30%，可按指标配置）才告警，没出声就是落在预期内；
3. **时间线去重**：每条发布记录带日期、指标、实际、预期、是否告警，同一数据不重复报告。

## 已覆盖指标 / Indicators

| 指标 | 发布机构 | 频率 | 说明 |
|---|---|---|---|
| 社会融资规模增量 | 央行 | 月 | 单月增量 vs 机构调研预期 |
| 新增人民币贷款 | 央行 | 月 | 基数小时同时给出调查区间位置 |
| 居民贷款单月增减 | 央行 | 月 | 由累计值相减得出，分短期/中长期 |
| M2 同比 | 央行 | 月 | |
| 财政收入/支出、土地出让收入、税收 | 财政部 | 月 | 累计口径，同比 |
| 国内手机出货量 | 信通院 | 月 | 消费弱信号之一 |
| 社零/工业增加值/固定资产投资 | 统计局 | 月 | vs 首席调研预期 |
| 中小微季度营业额 | 北大《中国小微经营者调查》 | 季 | 小微经营者平均季度营业收入，2020Q4–2026Q3 全序列在 `data/sme_quarterly_revenue.json` |
| 外汇储备 | 外汇局 | 月 | |
| 四本账收支缺口（分账） | 财政部 | 年 | 四本账分开列示不相加，2×2 小图（一般公共/政府性基金/国有资本经营/社会保险基金），蓝柱收入/橙柱支出/红线缺口或结余，2021–2025 执行数 + 2026 预算 |
| 全国法拍房挂拍量 | 中指研究院 CREIS 法拍数据库 | 月（年度柱） | 355城、全部物业类型、同一标的物剔重；2021–2025 全年柱 + 当年累计未满年度柱，法拍≠断供 |

## 用法 / Usage

```bash
# 列出注册指标
python -m cn_macro_watch list

# 录入一条发布值并做预期对照（偏离超阈值输出 ALERT）
python -m cn_macro_watch check --indicator social_financing --period 2026-11 --actual 1.60 --expected 1.925

# 查看时间线
python -m cn_macro_watch timeline
```

数据文件在 `data/` 下（JSON），示例数据为 2026 年 11 月已核实的公开数据。

## 数据口径说明 / Notes on definitions

- 居民贷款单月值：央行只公布累计值，单月 = 本月累计 − 上月累计；分项（短期/中长期）同理，个别月份为约数时会标注。
- 预期值来源须注明（路透/金十/第一财经首席调研等），口径不同时写清区间。
- 告警阈值默认实际偏离预期 ±30%；新增贷款等小基数指标同时报告在调查区间中的位置，避免百分比放大误导。
- 四本账收支缺口（分账）：四本账（一般公共预算/政府性基金预算/国有资本经营预算/社会保险基金预算）分开列示、不相加，2×2 小图；一般公共与政府性基金为缺口，国有资本经营与社保为结余（国资结余主要调入一般公共预算）。各账独立，内部划转不抵销（社保收入含财政补贴收入）。2021–2025 为预算执行数，2026 为预算草案数（浅色柱+虚线），与执行数不可直接比。预览页重点数据监控共 12 图。
- 税收分项：点击税收图任一年柱子查看该年分项金额、增量及同比（增量2019–2025年为当年减上年，2018年与2026年1–11月按同比反推）（2018–2025 全年、2026 年 1–11 月，财政部口径；合计=各税+城市维护建设税−出口退税，证券交易印花税为其中项）。
- Tax breakdown: click any year bar on the tax chart for item amounts, increments and YoY (increments: current minus prior year for 2019–2025; derived from YoY for 2018 and 2026 Jan–Nov) (2018–2025 full year, 2026 Jan–Nov, Ministry of Finance basis; total = taxes + urban maintenance tax − export rebates, securities stamp duty is a sub-item).
- The four budgets are shown separately (2×2 panels), never summed: general public and government-managed funds run gaps, state capital operation and social insurance run surpluses (state-capital surplus is mainly transferred into the general budget). Internal transfers are not netted out. 2021–2025 are execution figures; 2026 is the draft budget.
- 法拍房挂拍量：中指研究院 CREIS 口径（355城、全部物业类型、同一标的物跨平台跨拍次剔重计1件），住宅约占一半，法拍不等于断供；2023年79.6万套为初版口径（后修订77.5万套），当年柱为1–11月新上拍、未满年度与全年不可比；2017–2020年无同口径可信序列，不拼接。随中指法拍月报每月更新当年柱。
- Foreclosure listings use the China Index Academy (CREIS) definition: 355 cities, all property types, each asset counted once across platforms and auction rounds; residential is about half, and judicial auction does not equal mortgage default. The current-year bar is year-to-date new listings and is not comparable with full years; updated monthly with the CREIS report.

- 非金融部门债务：BIS 非金融部门信贷口径，卡内三页签：总量与分部门（上柱状总量、下折线分部门，政府为广义政府含城投估算、企业已剔除城投、居民）｜主要国家债务占 GDP（BIS 2026Q2，政府橙段）｜中国超日本预测折线（三情景虚线为外推，非预测承诺）；历年年末＋最新季度末，2026Q2 总量 436.9 万亿元、占 GDP 303.8%。下载 PNG 带图例。BIS 每季更新后同步。
- Non-financial sector debt uses the BIS total-credit definition: three in-card tabs: total & sectors (bars for the total, lines by sector; general government includes estimated LGFV debt, corporates exclude it) | major countries' debt-to-GDP (BIS 2026Q2, government in orange) | China-vs-Japan crossover scenario lines (dashed extrapolations, not a forecast promise); year-end plus latest quarter-end, 436.9 trillion yuan in 2026Q2, 303.8% of GDP. PNG downloads include legends.

## 更新策略 / Update strategy

数据更新不依赖任何人的本地机器：仓库自带 GitHub Actions 每天北京时间 10:10 自动抓取各官方数据源（外汇局/财政部/央行/统计局/信通院），有新发布才提交，预览页随数据自动更新。Fork 后启用 Actions + Pages 即可获得同样的自动更新。详见 [docs/UPDATE_STRATEGY.md](docs/UPDATE_STRATEGY.md)。

预览页：https://alastbing.github.io/cn-macro-watch/

## 路线图 / Roadmap

- [ ] 央行/统计局/财政部发布页自动抓取
- [ ] 预期值自动汇集（机构调研均值/中位/区间）
- [ ] 告警推送（邮件/Webhook）
- [ ] 指标图表导出

## 许可证 / License

MIT

## Agent Skill：macro-data-watch（无需写代码）

本仓库内置一个可直接给 AI 智能体读取的 Skill：[`skills/macro-data-watch/SKILL.md`](skills/macro-data-watch/SKILL.md)。

**其他人如何直接使用**：把该 Skill 装进你的智能体（复制 `skills/macro-data-watch/` 到智能体的 skills 目录，或让智能体读取本仓库），然后用一句话告诉它盯哪些指标——智能体就会按 Skill 里的规则自行完成官方数据抓取、预期对照、偏离阈值告警、时间线去重、图表关键节点标注与镜像一致性核对。**全程无需自行写代码、无需跑脚本**，Skill 就是一份智能体读得懂的说明书。

**No code required**: install [`skills/macro-data-watch/SKILL.md`](skills/macro-data-watch/SKILL.md) into your AI agent and tell it which indicators to watch. The agent reads the skill and does the fetching, expectation comparison, threshold alerting, timeline keeping, chart annotation, and mirror-consistency checking itself.
