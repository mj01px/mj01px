from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from activity_svg import grid_position, render


def test_grid_position_uses_sunday_weeks() -> None:
    first = dt.date(2025, 11, 30)  # a Sunday
    assert grid_position(first, first) == (0, 0)
    assert grid_position(dt.date(2025, 12, 6), first) == (0, 6)
    assert grid_position(dt.date(2025, 12, 7), first) == (1, 0)


def test_render_draws_one_cell_per_day_and_the_totals() -> None:
    start = dt.date(2026, 1, 4)
    days = [{"date": (start + dt.timedelta(days=i)).isoformat(), "count": i % 3, "level": i % 5} for i in range(30)]
    svg = render({"days": days, "total_contributions": 1051, "active_days": 20})
    assert svg.count('class="c"') == 30
    assert "1,051" in svg and ">20<" in svg
