"""Draw what each lexicon reads and writes, from the lexicons.

usage: python docs/img/plot_coverage.py [--check]
It also writes the alt text on the page. --check writes nothing and names each file that differs.
The features are the columns of docs/languages/index.md, from `facts` of scripts/language_table.py.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "scripts")]
from plot_style import command, image  # noqa: E402
import language_table  # noqa: E402

FEATURES = ["reads cardinals", "reads ordinals", "reads fractions", "own digits", "vague words", "long scale",
            "writes cardinals", "writes ordinals", "writes fractions"]


def data() -> dict:
    rows = []
    for path in sorted(language_table.LEXICONS.glob("*.json")):
        fact = language_table.facts(path.stem)
        fact["long scale"] = fact["scale"] == "long"
        rows.append({"lang": path.stem, **{feature: bool(fact[feature]) for feature in FEATURES}})
    totals = {feature: sum(row[feature] for row in rows) for feature in FEATURES}
    return {"features": FEATURES, "lexicons": len(rows), "totals": totals, "rows": rows}


def alt(data) -> str:
    n, totals = data["lexicons"], data["totals"]
    return (f"Of {n} lexicons, {totals['reads cardinals']} read cardinals, {totals['reads ordinals']} read ordinals and "
            f"{totals['reads fractions']} read fractions. {totals['writes cardinals']} write cardinals, "
            f"{totals['writes ordinals']} write ordinals and {totals['writes fractions']} write fractions. "
            f"{totals['long scale']} use the long scale.")


def draw(fig, theme, data):
    ax = fig.subplots()
    features, rows = data["features"], data["rows"]
    for y, feature in enumerate(features):
        xs = [x for x, row in enumerate(rows) if row[feature]]
        ax.scatter(xs, [y] * len(xs), marker="s", s=30, color=theme["series"][0])
        missing = [x for x, row in enumerate(rows) if not row[feature]]
        ax.scatter(missing, [y] * len(missing), marker="s", s=30, facecolor="none", edgecolor=theme["muted"])
    ax.set_yticks(range(len(features)),
                  [f"{f} ({data['totals'][f]}/{data['lexicons']})" for f in features])
    ax.set_xticks(range(len(rows)), [row["lang"] for row in rows], rotation=90, fontsize=7)
    ax.set_xlim(-1, len(rows))
    ax.set_ylim(len(features) - 0.5, -0.5)
    ax.grid(False)
    ax.set_title("What each lexicon reads and writes (filled: yes)")


def main() -> int:
    fresh = data()
    return command(__file__, draw, fresh, {"docs/languages/index.md": [image("coverage", alt(fresh))]},
                   width=9.0, height=3.8)


if __name__ == "__main__":
    sys.exit(main())
