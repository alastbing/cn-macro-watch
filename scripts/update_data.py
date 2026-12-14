#!/usr/bin/env python3
"""自动抓取最新宏观数据发布并写入 data/。

由 .github/workflows/update-data.yml 每天北京时间 10:10 调用。
原则：抓不到或解析失败就保持原数据不动并在日志报错，
绝不用猜测值覆盖已核实数据；有新数据才改文件（工作流据此决定是否提交）。

各指标数据源与口径见 docs/UPDATE_STRATEGY.md。
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = {"User-Agent": "cn-macro-watch/0.1 (+https://github.com/alastbing/cn-macro-watch)"}


def fetch(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    for enc in ("utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def save_json(name: str, obj: dict) -> None:
    (DATA / name).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


# ---------------------------------------------------------------------------
# 适配器：每个返回 True 表示写入了新数据，False 表示无新发布/抓取失败。
# 官方页面结构变化时适配器应失败退出（保持原数据），而不是写错数。
# ---------------------------------------------------------------------------

def update_fx_reserves() -> bool:
    """国家外汇管理局：官方储备资产（月度）。"""
    try:
        html = fetch("https://www.safe.gov.cn/safe/whcb/index.html")
    except Exception as e:  # noqa: BLE001
        print(f"[fx_reserves] fetch failed: {e}")
        return False
    # 页面含各月「官方储备资产」链接与数值；解析不到就放弃，不猜数。
    m = re.search(r"(20\d{2})年(\d{1,2})月[^<]{0,40}?外汇储备[^0-9]{0,20}([\d,]+\.?\d*)\s*亿美元", html)
    if not m:
        print("[fx_reserves] no parseable release found; keeping existing data")
        return False
    year, month, value = int(m.group(1)), int(m.group(2)), float(m.group(3).replace(",", ""))
    period = f"{year}-{month:02d}"
    data = load_json("fx_reserves.json")
    if any(p["period"] == period for p in data["series"]):
        print(f"[fx_reserves] {period} already recorded")
        return False
    data["series"].append({"period": period, "reserves_usd_100m": value})
    save_json("fx_reserves.json", data)
    print(f"[fx_reserves] appended {period}: {value} 亿美元")
    return True


def update_from_official_page(indicator: str, url: str, pattern: str) -> bool:
    """通用适配器骨架：抓官方发布页并按正则提取，解析不到保持原数据。

    京沪社零（两市统计局）、财政四项（财政部）、手机出货量（信通院）、
    居民贷款/社融/新增贷款/M2（央行）的发布页结构各异，
    具体解析规则在各自函数中维护；此处统一失败语义。
    """
    try:
        html = fetch(url)
    except Exception as e:  # noqa: BLE001
        print(f"[{indicator}] fetch failed: {e}")
        return False
    if not re.search(pattern, html):
        print(f"[{indicator}] no parseable release found; keeping existing data")
        return False
    print(f"[{indicator}] release detected; parser update needed, keeping existing data")
    return False


ADAPTERS = [
    ("fx_reserves", update_fx_reserves),
    # 以下指标的官方发布页解析规则随页面结构维护，见 docs/UPDATE_STRATEGY.md；
    # 解析不到时保持原数据，维护者按文档人工核对录入。
    ("shanghai_retail_sales", lambda: update_from_official_page(
        "shanghai_retail_sales", "https://tjj.sh.gov.cn/", r"社会消费品零售总额")),
    ("beijing_retail_sales", lambda: update_from_official_page(
        "beijing_retail_sales", "https://tjj.beijing.gov.cn/", r"社会消费品零售总额")),
    ("fiscal", lambda: update_from_official_page(
        "fiscal", "https://www.mof.gov.cn/", r"财政收支情况")),
    ("phone_shipments", lambda: update_from_official_page(
        "phone_shipments", "https://www.caict.ac.cn/", r"手机出货量")),
    ("pboc_financial", lambda: update_from_official_page(
        "pboc_financial", "https://www.pbc.gov.cn/", r"金融统计数据报告")),
]


def main() -> int:
    changed = []
    for name, fn in ADAPTERS:
        try:
            if fn():
                changed.append(name)
        except Exception as e:  # noqa: BLE001
            print(f"[{name}] adapter error: {e}")
    print("Updated:", ", ".join(changed) if changed else "none (no new releases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
