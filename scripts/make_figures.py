#!/usr/bin/env python3
"""Redraw Figure 1 (evidence status grid) and the TOC graphic from the ledger.

Both figures are generated from documents/pair_audit.tsv, so a change of a gate
status or of a disposition is carried into the figures without manual editing.
Output size and resolution match the journal layout: Figure 1 is 1980 x 1740 px
and the TOC graphic is 1950 x 1050 px (3.25 x 1.75 in), both at 600 dpi.

Requires matplotlib (see requirements-figures.txt).
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent  # archive root (contains scripts/ and documents/)
DPI = 600
INK = "#1b1b1b"
GREY_TEXT = "#707070"
GREY_HATCH = "#6e6e6e"
GREY_EDGE = "#bdbdbd"


def pt(px):
    """Convert pixels at 600 dpi to points."""
    return px * 72.0 / DPI


def canvas(width, height):
    fig = plt.figure(figsize=(width / DPI, height / DPI), dpi=DPI, facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def read_pairs():
    with (ROOT / "documents" / "pair_audit.tsv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def draw_status(ax, status, x, y, size):
    """Draw one gate cell: met = filled, unresolved = hatched, blocked = crossed."""
    if status == "met":
        ax.add_patch(Rectangle((x, y), size, size, facecolor=INK, edgecolor="none"))
    elif status == "unresolved":
        box = Rectangle((x, y), size, size, facecolor="white", edgecolor=GREY_HATCH,
                        linewidth=pt(6), joinstyle="miter")
        ax.add_patch(box)
        step = 40
        for offset in range(-int(size), int(size) + step, step):
            line, = ax.plot([x + offset, x + offset + size], [y + size, y], color=GREY_HATCH,
                            linewidth=pt(6), solid_capstyle="butt")
            line.set_clip_path(box)
    elif status == "blocked":
        ax.add_patch(Rectangle((x, y), size, size, facecolor="white", edgecolor=GREY_EDGE,
                               linewidth=pt(5), joinstyle="miter"))
        pad = 0.19 * size
        for a, b in (((x + pad, y + pad), (x + size - pad, y + size - pad)),
                     ((x + pad, y + size - pad), (x + size - pad, y + pad))):
            ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, linewidth=pt(9), solid_capstyle="round")
    else:
        raise ValueError(f"Unknown status: {status}")


def figure_grid(pairs, path):
    width, height = 1980, 1740
    fig, ax = canvas(width, height)
    size, pitch_x, pitch_y = 142, 173.4, 183.4
    left, top = 1214, 192
    for i, gate in enumerate(("G1", "G2", "G3", "G4")):
        ax.text(left + i * pitch_x + size / 2, 112, gate, ha="center", va="center",
                fontsize=pt(62), fontweight="bold", color=INK)
    for row, pair in enumerate(pairs):
        y = top + row * pitch_y
        mid = y + size / 2
        ax.text(1153, mid - 34, f"{pair['pair_id']}  {pair['compound_a']} / {pair['compound_b']}",
                ha="right", va="center", fontsize=pt(54), color=INK)
        ax.text(1153, mid + 40, f"{pair['target']} – {pair['e3']}", ha="right", va="center",
                fontsize=pt(48), color=GREY_TEXT)
        for i in range(4):
            draw_status(ax, pair[f"g{i + 1}"], left + i * pitch_x, y, size)
    legend_y, box = 1538, 107
    for x, status, label in ((20, "met", "met"), (530, "unresolved", "unresolved"),
                             (1041, "blocked", "blocked")):
        draw_status(ax, status, x, legend_y, box)
        ax.text(x + box + 23, legend_y + box / 2 + 4, label, ha="left", va="center",
                fontsize=pt(52), color=GREY_TEXT)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)


def figure_toc(pairs, path):
    width, height = 1950, 1050
    counts = Counter(p["disposition"] for p in pairs)
    fig, ax = canvas(width, height)
    ax.text(width / 2, 75, "Are published PROTAC data fit for this test?", ha="center", va="center",
            fontsize=pt(60), fontweight="bold", color=INK)
    boxes = ((20, 468, ["7 candidate", "degrader pairs"]),
             (644, 1307, ["4 evidence gates", "sites · assays", "structures · assembly"]),
             (1482, 1930, [f"{counts['eligible']} eligible", f"{counts['blocked']} blocked",
                           f"{counts['unresolved']} unresolved"]))
    if len(pairs) != 7:
        boxes[0][2][0] = f"{len(pairs)} candidate"
    top, bottom = 320, 758
    centre = (top + bottom) / 2
    for left, right, lines in boxes:
        ax.add_patch(Rectangle((left, top), right - left, bottom - top, facecolor="white",
                               edgecolor=INK, linewidth=pt(7), joinstyle="miter"))
        spacing = 80
        first = centre - spacing * (len(lines) - 1) / 2
        for k, text in enumerate(lines):
            ax.text((left + right) / 2, first + k * spacing, text, ha="center", va="center",
                    fontsize=pt(54), color=INK)
    for x0, x1 in ((482, 622), (1320, 1460)):
        ax.add_patch(FancyArrowPatch((x0, centre), (x1, centre), arrowstyle="-|>", mutation_scale=pt(42),
                                     linewidth=pt(7), color=INK, shrinkA=0, shrinkB=0))
    ax.text(width / 2, 900, "Record the reason a comparison stays unresolved", ha="center", va="center",
            fontsize=pt(56), color=GREY_TEXT)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=ROOT / "output",
                     help="Directory for the PNG files")
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    pairs = read_pairs()
    figure_grid(pairs, args.out / "figure1_evidence_status.png")
    figure_toc(pairs, args.out / "toc_graphic.png")
    print(f"Wrote figure1_evidence_status.png and toc_graphic.png in {args.out}")


if __name__ == "__main__":
    main()
