# 更新策略 / Update Strategy

本仓库的数据更新**不依赖任何人的本地机器**。更新由仓库自带的 GitHub Actions 定时任务完成，任何人 fork 后启用 Actions 即可获得同样的自动更新。

Data updates in this repository **do not depend on anyone's local machine**. A built-in GitHub Actions schedule does the updating; fork the repo, enable Actions, and you get the same automatic updates.

## 机制 / Mechanism

- `.github/workflows/update-data.yml`：每天北京时间 **10:10**（UTC 02:10）自动运行，也可手动触发（workflow_dispatch）。
- `scripts/update_data.py`：按指标逐个调用数据源适配器抓取最新发布，核对后写入 `data/` 下的 JSON；**有新数据才提交**（commit message 注明指标与周期），无新数据不产生空提交。
- 预览页（GitHub Pages）直接读取 `data/` 下的 JSON，数据提交后页面自动跟上，无需重新部署。
- 抓取失败或解析不到时**保持原数据不动**并在 Actions 日志中报错，绝不用猜测值覆盖已核实数据。

## 各指标数据源与节奏 / Sources and cadence

| 指标 | 官方数据源 | 发布节奏 | 适配器状态 |
|---|---|---|---|
| 外汇储备 | 国家外汇管理局（safe.gov.cn）官方储备资产表 | 每月约 7 日 | 自动抓取 |
| 中小微季度营业额 | 北大《中国小微经营者调查》季度报告 | 每季度后约 1 个月 | 报告为 PDF，人工核对后录入（见下） |
| 京沪社零 | 上海市统计局 / 北京市统计局月度发布 | 每月中旬 | 自动抓取 |
| 土地财政/税收/财政总收入/财政支出 | 财政部财政收支情况月度发布稿 | 每月中下旬 | 自动抓取 |
| 国内手机出货量 | 中国信通院月度报告 | 每月下旬 | 自动抓取 |
| 居民贷款单月增减 | 央行金融统计数据报告（累计值相减） | 每月中旬 | 自动抓取 |
| 社融/新增贷款/M2 | 央行金融统计数据报告 + 机构调研预期 | 每月中旬 | 实际值自动抓取；预期值人工录入并注明来源 |

## 图表横轴规则（与重点数据监控看板完全一致，不得乱改）

- 外汇储备：1978–至今年度折线；中小微：2020Q4 起季度折线；居民贷款：近 12 个月短期/中长期分组柱。
- 京沪社零：一图双线，横轴自 2026 年 4 月起每月向右延长一个月；北京单月同比只画官方公布的月份。
- 土地/税收/财政总收入/财政支出：**2018–至今年度柱/堆叠柱**，当年柱为当年累计未满年度值（斜纹标注）；每月财政数据发布后只更新当年那根柱，禁止改成逐月累计折线；年末转为全年柱，下一年新增一柱。税收每柱带预算完成度，总收入/支出带两本账堆叠分项。
- 手机出货量：月度柱滚动延长，无官方单月值的月份用约值并标注。

## 口径规则 / Definition rules

- 居民贷款单月值 = 本月累计 − 上月累计，分短期/中长期；约数月份在数据 `notes` 中标注。
- 财政总收入 = 一般公共预算收入 + 政府性基金收入；财政支出 = 一般公共预算支出 + 政府性基金支出。合并同比财政部不发布，留空不推算。
- 北京社零单月同比以官方公布为准，未公布月份留空断点，不补算。
- 预期对照告警阈值默认实际偏离预期 ±30%（`cn_macro_watch/indicators.py` 可配置）；预期值必须注明来源（路透/金十/第一财经首席调研等）。
- 每条数据点保留出处（发布机构 + 发布日期），口径冲突在 `notes` 中标明，不静默覆盖。

## 人工录入（少数指标）/ Manual entries

中小微季度营业额（PDF 报告）与预期值由维护者核对原文后用 CLI 录入：

```bash
python -m cn_macro_watch check --indicator sme_quarterly_revenue --period 2026Q4 --actual 9.5 --note "出处…"
```

录入后提交推送，预览页与时间线自动同步。

## Fork 使用 / Using a fork

1. Fork 本仓库；
2. 在 fork 的 **Settings → Actions** 启用工作流，**Settings → Pages** 选择 `main` 分支根目录；
3. 之后每天 10:10 自动抓取更新，预览页地址为 `https://<你的用户名>.github.io/cn-macro-watch/`；
4. 想改指标或阈值：编辑 `cn_macro_watch/indicators.py` 与 `scripts/update_data.py` 中的适配器。
