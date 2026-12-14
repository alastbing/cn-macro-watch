from cn_macro_watch.core import Release, record_release


def test_alert_threshold():
    r = Release("new_yuan_loans", "2026-11", actual=2200, expected=1450)
    assert r.is_alert is True
    assert round(r.deviation_pct, 1) == 51.7


def test_no_alert_within_threshold():
    r = Release("social_financing", "2026-11", actual=1.60, expected=1.925)
    assert r.is_alert is False


def test_dedup(tmp_path):
    path = tmp_path / "timeline.json"
    r = Release("m2_yoy", "2026-11", actual=7.1, expected=7.05)
    _, first = record_release(r, path)
    _, second = record_release(r, path)
    assert first is True
    assert second is False
