"""Static SVG of the recall vs alerts-per-km trade-off (T-11), without plotting dependencies.

Small multiples: one panel per window length, one line per signal component
(points ordered by threshold). Signal identity is carried by colour *and*
marker shape (circle = magnitude, square = vertical) so it never relies on
colour alone. The baseline V0 and the chosen configuration are ringed and
labelled; the alerts budget is a dashed vertical line.
"""

from __future__ import annotations

from html import escape
from math import ceil

import numpy as np
import pandas as pd

SIGNAL_LABEL = {"magnitude": "Magnitud total", "vertical": "Componente vertical"}
SIGNAL_CLASS = {"magnitude": "s1", "vertical": "s2"}

STYLE = """
.viz{--surface:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--muted:#898781;--grid:#e1e0d9;--axis:#c3c2b7;--s1:#2a78d6;--s2:#eb6834}
@media (prefers-color-scheme: dark){.viz{--surface:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--muted:#898781;--grid:#2c2c2a;--axis:#383835;--s1:#3987e5;--s2:#d95926}}
.bg{fill:var(--surface)} text{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;fill:var(--ink2);font-size:12px}
.title{fill:var(--ink);font-size:15px;font-weight:600} .sub{fill:var(--ink2);font-size:12px}
.tick{fill:var(--muted);font-size:11px} .grid{stroke:var(--grid);stroke-width:1} .axis{stroke:var(--axis);stroke-width:1}
.budget{stroke:var(--muted);stroke-width:1.5;stroke-dasharray:5 4}
.s1{stroke:var(--s1);fill:var(--s1)} .s2{stroke:var(--s2);fill:var(--s2)} .line{fill:none;stroke-width:2}
.pt{stroke:var(--surface);stroke-width:2} .ring{fill:none;stroke:var(--ink);stroke-width:1.5}
.note{fill:var(--ink);font-size:11px}
"""


def _marker(signal: str, x: float, y: float, size: float = 4.5) -> str:
    cls = SIGNAL_CLASS[signal]
    if signal == "vertical":
        return f'<rect class="pt {cls}" x="{x - size:.1f}" y="{y - size:.1f}" width="{2 * size:.1f}" height="{2 * size:.1f}" rx="1"/>'
    return f'<circle class="pt {cls}" cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}"/>'


def render_tradeoff_svg(totals: pd.DataFrame, *, budget: float, baseline: dict, chosen: dict,
                        title: str = "Recall frente a alertas por km") -> str:
    """Return an SVG string for pooled (``route == TOTAL``) sweep rows."""

    windows = sorted(totals["window_seconds"].unique())
    signals = [s for s in ("magnitude", "vertical") if s in set(totals["signal_component"])]
    width, height = 980, 440
    left, top, gap, panel_h = 56, 112, 34, 260
    panel_w = (width - left - 24 - gap * (len(windows) - 1)) / len(windows)
    x_max = max(1.0, ceil(max(float(totals["alerts_per_km"].max()), budget) + 0.5))
    x_ticks = np.arange(0, x_max + 1e-9, 2 if x_max > 10 else 1)

    def sx(value: float, i: int) -> float:
        return left + i * (panel_w + gap) + value / x_max * panel_w

    def sy(value: float) -> float:
        return top + panel_h - value * panel_h

    def same(row: dict, signal: str, window: float, threshold: float) -> bool:
        return (row["signal_component"] == signal and np.isclose(row["window_seconds"], window)
                and np.isclose(row["threshold"], threshold))

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" class="viz" viewBox="0 0 {width} {height}" '
           f'width="{width}" height="{height}" role="img" aria-label="{escape(title)}">',
           f"<style>{STYLE}</style>", f'<rect class="bg" width="{width}" height="{height}"/>',
           f'<text class="title" x="{left}" y="26">{escape(title)}</text>',
           f'<text class="sub" x="{left}" y="46">Total de ambos recorridos de exploración. Cada punto es un umbral '
           f'(2,5 a 6,0); a la izquierda, umbrales altos. Línea punteada: presupuesto de {budget:g} alertas/km.</text>']
    # Legend: always present for two series; marker shape repeats the identity.
    lx = left
    for signal in signals:
        out.append(_marker(signal, lx + 6, 68))
        out.append(f'<text x="{lx + 16}" y="72">{SIGNAL_LABEL[signal]}</text>')
        lx += 170
    out.append(f'<circle class="ring" cx="{lx + 6}" cy="68" r="8"/><text x="{lx + 20}" y="72">V0 actual (B) y elegida (E)</text>')

    for i, window in enumerate(windows):
        x0 = left + i * (panel_w + gap)
        out.append(f'<text class="note" x="{x0}" y="{top - 8}">Ventana {str(window).replace(".", ",")} s</text>')
        for tick in np.arange(0, 1.0001, 0.2):
            y = sy(tick)
            out.append(f'<line class="grid" x1="{x0:.1f}" x2="{x0 + panel_w:.1f}" y1="{y:.1f}" y2="{y:.1f}"/>')
            if i == 0:
                out.append(f'<text class="tick" x="{x0 - 8}" y="{y + 4:.1f}" text-anchor="end">{int(tick * 100)} %</text>')
        out.append(f'<line class="axis" x1="{x0:.1f}" x2="{x0 + panel_w:.1f}" y1="{sy(0):.1f}" y2="{sy(0):.1f}"/>')
        for tick in x_ticks:
            out.append(f'<text class="tick" x="{sx(tick, i):.1f}" y="{sy(0) + 16:.1f}" text-anchor="middle">{tick:g}</text>')
        bx = sx(budget, i)
        out.append(f'<line class="budget" x1="{bx:.1f}" x2="{bx:.1f}" y1="{top:.1f}" y2="{sy(0):.1f}"/>')
        for signal in signals:
            rows = totals[(totals["signal_component"] == signal) & np.isclose(totals["window_seconds"], window)]
            rows = rows.sort_values("threshold")
            points = [(sx(r.alerts_per_km, i), sy(r.recall)) for r in rows.itertuples()]
            if len(points) > 1:
                path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
                out.append(f'<polyline class="line {SIGNAL_CLASS[signal]}" points="{path}"/>')
            for r, (x, y) in zip(rows.itertuples(), points):
                out.append(_marker(signal, x, y))
                for tag, ref in (("B", baseline), ("E", chosen)):
                    if ref and same(ref, signal, window, r.threshold):
                        dy = -14 if tag == "E" else 20
                        out.append(f'<circle class="ring" cx="{x:.1f}" cy="{y:.1f}" r="8"/>')
                        out.append(f'<text class="note" x="{x + 10:.1f}" y="{y + dy:.1f}">{tag}: umbral '
                                   f'{str(r.threshold).replace(".", ",")}, {r.recall * 100:.0f} %</text>')
        out.append(f'<text class="tick" x="{x0 + panel_w / 2:.1f}" y="{sy(0) + 34:.1f}" text-anchor="middle">alertas por km</text>')
    out.append(f'<text class="tick" transform="translate(14 {top + panel_h / 2:.0f}) rotate(-90)" text-anchor="middle">recall (marcas con detección)</text>')
    out.append("</svg>")
    return "\n".join(out)
