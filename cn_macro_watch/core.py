"""预期对照与时间线去重核心逻辑。"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path

from .indicators import INDICATORS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TIMELINE_FILE = DATA_DIR / "timeline.json"


@dataclass
class Release:
    indicator: str
    period: str  # e.g. "2026-11"
    actual: float
    expected: float | None = None
    expected_source: str | None = None
    note: str | None = None

    @property
    def deviation_pct(self) -> float | None:
        if self.expected in (None, 0):
            return None
        return (self.actual - self.expected) / abs(self.expected) * 100

    @property
    def is_alert(self) -> bool:
        meta = INDICATORS.get(self.indicator, {})
        threshold = meta.get("alert_threshold_pct")
        dev = self.deviation_pct
        if threshold is None or dev is None:
            return False
        return abs(dev) >= threshold


def load_timeline(path: Path = TIMELINE_FILE) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def record_release(release: Release, path: Path = TIMELINE_FILE) -> tuple[dict, bool]:
    """写入时间线并去重。返回 (记录, 是否新增)。同一指标+周期只保留一条。"""
    timeline = load_timeline(path)
    key = (release.indicator, release.period)
    for existing in timeline:
        if (existing["indicator"], existing["period"]) == key:
            return existing, False
    entry = asdict(release)
    entry["deviation_pct"] = (
        round(release.deviation_pct, 1) if release.deviation_pct is not None else None
    )
    entry["alert"] = release.is_alert
    timeline.append(entry)
    timeline.sort(key=lambda e: (e["period"], e["indicator"]), reverse=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    return entry, True
