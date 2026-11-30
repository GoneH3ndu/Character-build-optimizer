import csv
import html
import math
import os
import statistics
from collections import defaultdict


def load_rows(csv_path: str):
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for r in reader:
            rows.append({k: float(v) if k not in ("n", "trial") else int(v) for k, v in r.items()})
    return rows


def _svg_header(width: int, height: int) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" style="font-family: Arial, sans-serif; background: #ffffff;">'
    )


def _polyline(pts):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def write_runtime_svg(sizes, bf_ms, ga_ms, dp_ms, out_path: str) -> None:
    w_img, h_img = 900, 540
    left, right, top, bottom = 95, 860, 75, 455
    plot_w = right - left
    plot_h = bottom - top

    all_vals = [v for v in bf_ms + ga_ms + dp_ms if v > 0]
    min_exp = math.floor(math.log10(min(all_vals)))
    max_exp = math.ceil(math.log10(max(all_vals)))
    y_min = 10.0 ** min_exp
    y_max = 10.0 ** max_exp

    def x_pos(n_val: int) -> float:
        idx = sizes.index(n_val)
        return left + (idx / max(1, len(sizes) - 1)) * plot_w

    def y_pos(val: float) -> float:
        clamped = max(val, y_min)
        frac = (math.log10(clamped) - min_exp) / max(1e-9, (max_exp - min_exp))
        return bottom - frac * plot_h

    parts = [_svg_header(w_img, h_img)]
    parts.append(f'<text x="{w_img/2:.0f}" y="32" text-anchor="middle" font-size="20" font-weight="bold" fill="#111827">{html.escape("Runtime Scaling by Problem Size (Mean over 10 Instances per Size)")}</text>')
    parts.append(f'<text x="{(left+right)/2:.0f}" y="522" text-anchor="middle" font-size="15" font-weight="bold" fill="#111827">{html.escape("Total Pool Size n (Items + Skills)")}</text>')
    parts.append(f'<text x="26" y="{(top+bottom)/2:.0f}" text-anchor="middle" font-size="15" font-weight="bold" fill="#111827" transform="rotate(-90 26 {(top+bottom)/2:.0f})">{html.escape("Mean Runtime per Instance (ms, log10 scale)")}</text>')

    for exp in range(min_exp, max_exp + 1):
        val = 10.0 ** exp
        yp = y_pos(val)
        parts.append(f'<line x1="{left}" y1="{yp:.1f}" x2="{right}" y2="{yp:.1f}" stroke="#e5e7eb" stroke-dasharray="4,4"/>')
        parts.append(f'<text x="{left-10}" y="{yp+5:.1f}" text-anchor="end" font-size="13" fill="#374151">{val:g} ms</text>')

    for n_val in sizes:
        xp = x_pos(n_val)
        parts.append(f'<line x1="{xp:.1f}" y1="{bottom}" x2="{xp:.1f}" y2="{bottom+6}" stroke="#374151"/>')
        parts.append(f'<text x="{xp:.1f}" y="{bottom+24}" text-anchor="middle" font-size="13" fill="#374151">{n_val}</text>')

    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#111827" stroke-width="1.5"/>')
    parts.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#111827" stroke-width="1.5"/>')

    series = [
        ("Brute Force (Exhaustive)", "#d95f02", bf_ms, "circle"),
        ("Genetic Algorithm (Mean of 5 seeds)", "#7570b3", ga_ms, "square"),
        ("Dynamic Programming (2D Knapsack)", "#1b9e77", dp_ms, "triangle"),
    ]
    for name, color, vals, marker in series:
        pts = [(x_pos(n_val), y_pos(v)) for n_val, v in zip(sizes, vals)]
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{_polyline(pts)}"/>')
        for xp, yp in pts:
            if marker == "circle":
                parts.append(f'<circle cx="{xp:.1f}" cy="{yp:.1f}" r="5" fill="{color}"/>')
            elif marker == "square":
                parts.append(f'<rect x="{xp-4.5:.1f}" y="{yp-4.5:.1f}" width="9" height="9" fill="{color}"/>')
            else:
                parts.append(f'<polygon points="{xp:.1f},{yp-6:.1f} {xp-5.5:.1f},{yp+4.5:.1f} {xp+5.5:.1f},{yp+4.5:.1f}" fill="{color}"/>')

    leg_x, leg_y = left + 18, top + 14
    parts.append(f'<rect x="{leg_x}" y="{leg_y}" width="320" height="86" rx="6" fill="#ffffff" stroke="#d1d5db"/>')
    for idx, (name, color, _, marker) in enumerate(series):
        ly = leg_y + 22 + idx * 24
        parts.append(f'<line x1="{leg_x+12}" y1="{ly}" x2="{leg_x+36}" y2="{ly}" stroke="{color}" stroke-width="3"/>')
        if marker == "circle":
            parts.append(f'<circle cx="{leg_x+24}" cy="{ly}" r="4.5" fill="{color}"/>')
        elif marker == "square":
            parts.append(f'<rect x="{leg_x+20}" y="{ly-4}" width="8" height="8" fill="{color}"/>')
        else:
            parts.append(f'<polygon points="{leg_x+24},{ly-5} {leg_x+19},{ly+4} {leg_x+29},{ly+4}" fill="{color}"/>')
        parts.append(f'<text x="{leg_x+45}" y="{ly+4}" font-size="13" fill="#111827">{html.escape(name)}</text>')

    parts.append("</svg>")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def write_quality_svg(sizes, dp_pct, ga_mean_pct, ga_best_pct, ga_worst_pct, out_path: str) -> None:
    w_img, h_img = 900, 540
    left, right, top, bottom = 95, 860, 75, 455
    plot_w = right - left
    plot_h = bottom - top

    y_min = max(0.0, float(int(min(ga_worst_pct)) - 5))
    y_max = 102.0

    def x_pos(n_val: int) -> float:
        idx = sizes.index(n_val)
        return left + (idx / max(1, len(sizes) - 1)) * plot_w

    def y_pos(val: float) -> float:
        frac = (val - y_min) / max(1e-9, (y_max - y_min))
        return bottom - frac * plot_h

    parts = [_svg_header(w_img, h_img)]
    parts.append(f'<text x="{w_img/2:.0f}" y="32" text-anchor="middle" font-size="20" font-weight="bold" fill="#111827">{html.escape("Solution Quality vs. Optimal (Mean over 10 Instances per Size)")}</text>')
    parts.append(f'<text x="{(left+right)/2:.0f}" y="522" text-anchor="middle" font-size="15" font-weight="bold" fill="#111827">{html.escape("Total Pool Size n (Items + Skills)")}</text>')
    parts.append(f'<text x="26" y="{(top+bottom)/2:.0f}" text-anchor="middle" font-size="15" font-weight="bold" fill="#111827" transform="rotate(-90 26 {(top+bottom)/2:.0f})">{html.escape("Combat Power Achieved (% of Optimal)")}</text>')

    ticks = 6
    for i in range(ticks + 1):
        val = y_min + (i / ticks) * (y_max - y_min)
        yp = y_pos(val)
        parts.append(f'<line x1="{left}" y1="{yp:.1f}" x2="{right}" y2="{yp:.1f}" stroke="#e5e7eb" stroke-dasharray="4,4"/>')
        parts.append(f'<text x="{left-10}" y="{yp+5:.1f}" text-anchor="end" font-size="13" fill="#374151">{val:.1f}%</text>')

    for n_val in sizes:
        xp = x_pos(n_val)
        parts.append(f'<line x1="{xp:.1f}" y1="{bottom}" x2="{xp:.1f}" y2="{bottom+6}" stroke="#374151"/>')
        parts.append(f'<text x="{xp:.1f}" y="{bottom+24}" text-anchor="middle" font-size="13" fill="#374151">{n_val}</text>')

    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#111827" stroke-width="1.5"/>')
    parts.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#111827" stroke-width="1.5"/>')

    top_pts = [(x_pos(n_val), y_pos(v)) for n_val, v in zip(sizes, ga_best_pct)]
    bot_pts = [(x_pos(n_val), y_pos(v)) for n_val, v in zip(sizes, ga_worst_pct)]
    poly_pts = top_pts + list(reversed(bot_pts))
    parts.append(f'<polygon points="{_polyline(poly_pts)}" fill="#7570b3" fill-opacity="0.16" stroke="none"/>')

    dp_pts = [(x_pos(n_val), y_pos(v)) for n_val, v in zip(sizes, dp_pct)]
    ga_m_pts = [(x_pos(n_val), y_pos(v)) for n_val, v in zip(sizes, ga_mean_pct)]
    ga_b_pts = [(x_pos(n_val), y_pos(v)) for n_val, v in zip(sizes, ga_best_pct)]

    parts.append(f'<polyline fill="none" stroke="#1b9e77" stroke-width="3" points="{_polyline(dp_pts)}"/>')
    parts.append(f'<polyline fill="none" stroke="#7570b3" stroke-width="3" points="{_polyline(ga_m_pts)}"/>')
    parts.append(f'<polyline fill="none" stroke="#7570b3" stroke-width="2" stroke-dasharray="6,4" points="{_polyline(ga_b_pts)}"/>')

    for xp, yp in dp_pts:
        parts.append(f'<polygon points="{xp:.1f},{yp-6:.1f} {xp-5.5:.1f},{yp+4.5:.1f} {xp+5.5:.1f},{yp+4.5:.1f}" fill="#1b9e77"/>')
    for xp, yp in ga_m_pts:
        parts.append(f'<rect x="{xp-4.5:.1f}" y="{yp-4.5:.1f}" width="9" height="9" fill="#7570b3"/>')

    leg_x, leg_y = left + 18, bottom - 118
    parts.append(f'<rect x="{leg_x}" y="{leg_y}" width="375" height="106" rx="6" fill="#ffffff" stroke="#d1d5db"/>')
    items = [
        ("Brute Force & DP (100.0% Optimal)", "#1b9e77", "solid"),
        ("GA Mean of 5 Seeds (Mean across trials)", "#7570b3", "solid"),
        ("GA Best of 5 Seeds (Mean across trials)", "#7570b3", "dash"),
        ("GA Worst-Best Seed Range", "#7570b3", "band"),
    ]
    for idx, (label, color, style) in enumerate(items):
        ly = leg_y + 20 + idx * 23
        if style == "band":
            parts.append(f'<rect x="{leg_x+12}" y="{ly-6}" width="24" height="12" fill="{color}" fill-opacity="0.25"/>')
        elif style == "dash":
            parts.append(f'<line x1="{leg_x+12}" y1="{ly}" x2="{leg_x+36}" y2="{ly}" stroke="{color}" stroke-width="2.5" stroke-dasharray="6,4"/>')
        else:
            parts.append(f'<line x1="{leg_x+12}" y1="{ly}" x2="{leg_x+36}" y2="{ly}" stroke="{color}" stroke-width="3"/>')
        parts.append(f'<text x="{leg_x+45}" y="{ly+4}" font-size="13" fill="#111827">{html.escape(label)}</text>')

    parts.append("</svg>")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def make_plots() -> None:
    base_dir = os.path.dirname(__file__)
    csv_path = os.path.join(base_dir, "results", "results.csv")
    out_dir = os.path.join(base_dir, "results")
    rows = load_rows(csv_path)

    by_n = defaultdict(list)
    for r in rows:
        by_n[r["n"]].append(r)

    sizes = sorted(by_n.keys())
    bf_ms = [statistics.mean(r["bf_time"] * 1000 for r in by_n[n]) for n in sizes]
    dp_ms = [statistics.mean(r["dp_time"] * 1000 for r in by_n[n]) for n in sizes]
    ga_ms = [statistics.mean(r["ga_time"] * 1000 for r in by_n[n]) for n in sizes]

    dp_pct = [100.0 for _ in sizes]
    ga_mean_pct = [statistics.mean((r["ga_val"] / r["bf_val"]) * 100.0 for r in by_n[n]) for n in sizes]
    ga_best_pct = [statistics.mean((r["ga_val_best"] / r["bf_val"]) * 100.0 for r in by_n[n]) for n in sizes]
    ga_worst_pct = [statistics.mean((r["ga_val_worst"] / r["bf_val"]) * 100.0 for r in by_n[n]) for n in sizes]

    rt_svg = os.path.join(out_dir, "runtime.svg")
    ql_svg = os.path.join(out_dir, "quality.svg")
    write_runtime_svg(sizes, bf_ms, ga_ms, dp_ms, rt_svg)
    write_quality_svg(sizes, dp_pct, ga_mean_pct, ga_best_pct, ga_worst_pct, ql_svg)
    print(f"Saved {rt_svg}")
    print(f"Saved {ql_svg}")


if __name__ == "__main__":
    make_plots()