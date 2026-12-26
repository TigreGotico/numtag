"""Shared matplotlib style for docs plots. Copy this file into docs/img/ of a repo.

    from plot_style import save

    def draw(fig, theme, data):
        ax = fig.subplots()
        ax.barh(list(data), list(data.values()), color=theme["series"][0])
        ax.set_xlabel("PER (%)")

    save("docs/img/per-by-language", draw, per)   # writes .json and .png

save() writes the data to <stem>.json, then calls draw once with the light theme and writes <stem>.png.
A figure check compares the JSON with a fresh read, because the PNG bytes move
between matplotlib versions. With DOCS_FIGURES_DATA_ONLY set, only the JSON is
written, and matplotlib is not needed. Embed the figure with:

    ![<the main result, in words>](img/per-by-language.png)

Each figure is one PNG on a white background. There is no dark variant and no SVG.

A figure script ends with ``command``, which writes the figure and the sentences of the pages that
hold its numbers, or only compares them with ``--check``.

The categorical order is fixed: series 1 takes theme["series"][0], and so on.
Fold a ninth series into "Other". Colours come from the reference palette of the
dataviz skill; the steps are validated for colour-vision deficiency.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]

LIGHT = {
    "surface": "#ffffff", "text": "#191919", "muted": "#666666", "grid": "#e6e6e6",
    "series": ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"],
    "sequential": "Blues",
}


def style(theme):
    import matplotlib

    return {
        "figure.facecolor": theme["surface"], "axes.facecolor": theme["surface"],
        "savefig.facecolor": theme["surface"],
        "text.color": theme["text"], "axes.labelcolor": theme["text"], "axes.titlecolor": theme["text"],
        "xtick.color": theme["muted"], "ytick.color": theme["muted"], "axes.edgecolor": theme["muted"],
        "axes.grid": True, "axes.axisbelow": True, "grid.color": theme["grid"], "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.prop_cycle": matplotlib.cycler(color=theme["series"]),
        "font.family": "sans-serif", "font.size": 10,
        "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "lines.linewidth": 2, "lines.markersize": 6,
        "legend.frameon": False,
    }


def save(stem, draw, data, width=7.0, height=3.6, dpi=150):
    """Write <stem>.json, then <stem>.png on a white background. draw(fig, theme, data) builds the plot."""
    with open(f"{stem}.json", "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=1, ensure_ascii=False)
        handle.write("\n")
    if os.environ.get("DOCS_FIGURES_DATA_ONLY"):
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context(style(LIGHT)):
        fig = plt.figure(figsize=(width, height), layout="constrained")
        draw(fig, LIGHT, data)
        fig.savefig(f"{stem}.png", dpi=dpi, metadata={"Software": None})
        plt.close(fig)


def image(name, alt):
    """The pattern and the text of the alt text of a figure, for ``command``."""
    return rf"!\[[^\]]*\]\((?=[^)]*\b{name}\.png\))", f"![{alt}]("


def sentence(text):
    """The same for a sentence that holds numbers: its pattern has any number in the place of each one."""
    return re.sub(r"\d+(\\\.\d+)?", lambda _: r"\d+(?:\.\d+)?", re.escape(text)), text


def command(script, draw, data, texts, **size):
    """Write the figure that ``script`` is named after, and put each text of ``texts`` ({page: [(pattern, text)]})
    in the place of the one match of its pattern. With --check, write nothing, name each file that differs, and
    return 1 if there is one."""
    script = Path(script).resolve()
    stem = script.with_name(script.stem.removeprefix("plot_").replace("_", "-"))
    pages, stale = {}, []
    for page, pairs in texts.items():
        old = new = (ROOT / page).read_text(encoding="utf-8")
        for pattern, text in pairs:
            new, count = re.subn(pattern, lambda _: text, new, flags=re.MULTILINE)
            if count != 1:
                sys.exit(f"{page} has {count} places for: {text}")
        if new != old:
            pages[page] = new
    if "--check" not in sys.argv:
        save(str(stem), draw, data, **size)
        for page, text in pages.items():
            (ROOT / page).write_text(text, encoding="utf-8")
        return 0
    if json.loads(stem.with_suffix(".json").read_text(encoding="utf-8")) != data:
        stale.append(stem.with_suffix(".json").relative_to(ROOT))
    for path in [*stale, *pages]:
        print(f"{path} differs from the data: run python {script.relative_to(ROOT)}")
    return int(bool(stale or pages))
