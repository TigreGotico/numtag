"""Draw the gold score ("Share") of each gold set from benchmarks/results.json.

usage: python docs/img/plot_share.py [--check]
It also writes the alt text on the pages. --check writes nothing and names each file that differs.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT)]
from plot_style import command, image  # noqa: E402
import language_table  # noqa: E402


def data() -> dict:
    from numtag.tagger import lexicon_name
    results = json.loads(language_table.RESULTS.read_text(encoding="utf-8"))
    leaders = {lexicon_name(tag) for tag in language_table.LEADERS}
    rows = [{"lang": lang, "rows": r["rows"], "rows_right": r["rows_right"],
             "share": round(100 * r["rows_right"] / r["rows"], 1), "leader": lang in leaders}
            for lang, r in results.items()]
    rows.sort(key=lambda row: (row["share"], row["rows"], row["lang"]))
    return {"rows": rows}


def alt(data) -> str:
    rows = data["rows"]
    full = sum(row["share"] == 100 for row in rows)
    low = ", ".join(f"{row['lang']} at {row['share']} %" for row in rows[:3])
    return f"{full} of {len(rows)} gold sets score 100 %. The lowest are {low}."


def draw(fig, theme, data):
    ax = fig.subplots()
    rows = data["rows"]
    colours = [theme["series"][1] if row["leader"] else theme["series"][0] for row in rows]
    ax.barh([row["lang"] for row in rows], [row["share"] for row in rows], color=colours)
    for index, row in enumerate(rows):
        ax.text(row["share"] + 0.05, index, f"{row['share']:.1f}", va="center", fontsize=7, color=theme["muted"])
    ax.set_xlim(95, 100.8)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.tick_params(axis="y", labelsize=7)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Gold rows read right (%)")
    ax.set_title("Gold score per language (orange: leader languages)")


def main() -> int:
    fresh = data()
    text = [image("share", alt(fresh))]
    return command(__file__, draw, fresh, {"docs/index.md": text, "docs/languages/index.md": text}, height=9.5)


if __name__ == "__main__":
    sys.exit(main())
