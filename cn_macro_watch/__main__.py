"""命令行入口：list / check / timeline。"""

import argparse
import sys

from .core import Release, load_timeline, record_release
from .indicators import INDICATORS


def cmd_list(_args) -> int:
    for key, meta in INDICATORS.items():
        threshold = meta["alert_threshold_pct"]
        t = f"±{threshold:.0f}%" if threshold else "—"
        print(f"{key:26s} {meta['name']}（{meta['agency']}，{meta['unit']}，告警阈值 {t}）")
    return 0


def cmd_check(args) -> int:
    if args.indicator not in INDICATORS:
        print(f"未知指标：{args.indicator}（先跑 list 看注册表）", file=sys.stderr)
        return 2
    release = Release(
        indicator=args.indicator,
        period=args.period,
        actual=args.actual,
        expected=args.expected,
        expected_source=args.source,
        note=args.note,
    )
    entry, is_new = record_release(release)
    meta = INDICATORS[args.indicator]
    dev = entry["deviation_pct"]
    dev_text = f"，偏离预期 {dev:+.1f}%" if dev is not None else ""
    flag = "ALERT" if entry["alert"] else "OK"
    dup = "" if is_new else "（已存在，未重复记录）"
    print(
        f"[{flag}] {meta['name']} {args.period}：实际 {args.actual} {meta['unit']}"
        f"{dev_text}{dup}"
    )
    return 0


def cmd_timeline(_args) -> int:
    for entry in load_timeline():
        meta = INDICATORS.get(entry["indicator"], {})
        name = meta.get("name", entry["indicator"])
        flag = "ALERT" if entry["alert"] else "    "
        dev = entry["deviation_pct"]
        dev_text = f" 偏离 {dev:+.1f}%" if dev is not None else ""
        print(f"{entry['period']} [{flag}] {name}：{entry['actual']}{dev_text}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="cn-macro-watch", description="中文宏观数据监控工具")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="列出注册指标").set_defaults(func=cmd_list)

    p_check = sub.add_parser("check", help="录入发布值并做预期对照")
    p_check.add_argument("--indicator", required=True)
    p_check.add_argument("--period", required=True, help="如 2026-11")
    p_check.add_argument("--actual", required=True, type=float)
    p_check.add_argument("--expected", type=float, default=None)
    p_check.add_argument("--source", default=None, help="预期来源，如 路透/第一财经首席调研")
    p_check.add_argument("--note", default=None)
    p_check.set_defaults(func=cmd_check)

    sub.add_parser("timeline", help="查看时间线").set_defaults(func=cmd_timeline)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
