"""Render data/contributions.json as the README's activity section.

Matches the other README images: GitHub's dark background, hairline rule, mono
labels and GitHub's own contribution colors. Cells pop in with a left to right
wave once, timed after the hero section so the page builds top to bottom.

Usage:
    python scripts/activity_svg.py [output.svg]
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "contributions.json"
OUT_PATH = ROOT / "activity.svg"

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
BG = "#0d1117"
RULE = "#21262d"
INK = "#e6edf3"
MUTED = "#7d8590"
LEVEL_COLORS = ("#161b22", "#0e4429", "#006d32", "#26a641", "#39d353")

WIDTH = 1280
HEIGHT = 360
PAD_X = 72
CELL = 17
GAP = 4
PITCH = CELL + GAP
RULE_Y = 48
HEADER_Y = 86
MONTH_Y = 132
GRID_Y = 144
START_S = 0.45  # after the hero section's reveal
CSS = (
    ".h{opacity:0;animation:fade .7s ease-out forwards}"
    ".c{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .5s cubic-bezier(.2,.7,.2,1.3) forwards}"
    "@keyframes fade{from{opacity:0}to{opacity:1}}"
    "@keyframes pop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:scale(1)}}"
    "@media (prefers-reduced-motion:reduce){.h,.c{opacity:1;animation:none}}"
)
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def grid_position(day: dt.date, first: dt.date) -> tuple[int, int]:
    """Column (week) and row (Sunday = 0) of a day, with weeks starting on Sunday."""
    first_sunday = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    return (day - first_sunday).days // 7, (day.weekday() + 1) % 7


def month_labels(days: list[dt.date]) -> list[tuple[int, str]]:
    """Week column where each month starts; drops a first label too close to the next."""
    first = days[0]
    labels: list[tuple[int, str]] = []
    for day in days:
        if day.day == 1 or day == first:
            col, _ = grid_position(day, first)
            if day.day != 1:
                col += 1 if day.weekday() != 6 else 0
            labels.append((col, MONTHS[day.month - 1]))
    if len(labels) > 1 and labels[1][0] - labels[0][0] < 3:
        labels.pop(0)
    return labels


def render(data: dict[str, Any]) -> str:
    days = [(dt.date.fromisoformat(d["date"]), int(d["level"])) for d in data["days"]]
    first = days[0][0]
    total = f"{data['total_contributions']:,}"
    active = f"{data['active_days']:,}"

    cells = []
    for day, level in days:
        col, row = grid_position(day, first)
        delay = START_S + 0.25 + col * 0.018 + row * 0.03
        cells.append(
            f'<rect class="c" style="animation-delay:{delay:.2f}s" x="{PAD_X + col * PITCH}" '
            f'y="{GRID_Y + row * PITCH}" width="{CELL}" height="{CELL}" rx="4" fill="{LEVEL_COLORS[min(level, 4)]}"/>'
        )

    months = "".join(
        f'<text x="{PAD_X + col * PITCH}" y="{MONTH_Y}" font-size="13" fill="{MUTED}">{name}</text>'
        for col, name in month_labels([d for d, _ in days])
    )

    legend_y = GRID_Y + 7 * PITCH - GAP + 28
    right = WIDTH - PAD_X
    swatches = "".join(
        f'<rect x="{right - 40 - (5 - i) * 19}" y="{legend_y}" width="13" height="13" rx="3" fill="{c}"/>'
        for i, c in enumerate(LEVEL_COLORS)
    )

    label = escape(f"{data['total_contributions']} contributions on {data['active_days']} days in the last year")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'font-family="{MONO}" role="img" aria-label="{label}">'
        f"<style>{CSS}</style>"
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>'
        f'<g class="h" style="animation-delay:{START_S:.2f}s">'
        f'<line x1="{PAD_X}" y1="{RULE_Y + 0.5}" x2="{right}" y2="{RULE_Y + 0.5}" stroke="{RULE}"/>'
        f'<text x="{PAD_X}" y="{HEADER_Y}" font-size="15" letter-spacing="2" fill="{MUTED}">ACTIVITY</text>'
        f'<text x="{right}" y="{HEADER_Y}" font-size="15" fill="{MUTED}" text-anchor="end">'
        f'<tspan fill="{INK}">{total}</tspan> contributions · <tspan fill="{INK}">{active}</tspan> active days'
        " · last 12 months</text>"
        + months
        + "</g>"
        + "".join(cells)
        + f'<g class="h" style="animation-delay:{START_S + 1.3:.2f}s">'
        + f'<text x="{right - 40 - 5 * 19 - 8}" y="{legend_y + 11}" font-size="13" fill="{MUTED}" '
        'text-anchor="end">less</text>'
        + swatches
        + f'<text x="{right}" y="{legend_y + 11}" font-size="13" fill="{MUTED}" text-anchor="end">more</text>'
        + "</g></svg>"
    )


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT_PATH
    data = json.loads(DATA_PATH.read_text())
    out.write_text(render(data) + "\n")
    print(f"activity_svg: wrote {out.name} ({data['total_contributions']} contributions)")


if __name__ == "__main__":
    main()
