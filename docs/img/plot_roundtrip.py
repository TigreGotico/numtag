"""Draw the share of spellings that read back, per language, from benchmarks/roundtrip.json.

usage: python docs/img/plot_roundtrip.py [--check]
It also writes the alt text of docs/round-trip.md and the round-trip sentence of docs/index.md.
--check writes nothing and names each file that differs.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from plot_style import command, image, sentence  # noqa: E402


def data() -> dict:
    result = json.loads((ROOT / "benchmarks" / "roundtrip.json").read_text(encoding="utf-8"))
    rows = []
    for lang, cells in result.items():
        spellings = sum(cell["spellings"] for cell in cells.values())
        failures = sum(cell["failures"] for cell in cells.values())
        rows.append({"lang": lang, "spellings": spellings, "failures": failures,
                     "share": round(100 * (spellings - failures) / spellings, 1)})
    rows.sort(key=lambda row: (row["share"], row["lang"]))
    return {"rows": rows}


def alt(data) -> str:
    rows = data["rows"]
    full = sum(row["failures"] == 0 for row in rows)
    low = ", ".join(f"{row['lang']} at {row['share']} %" for row in rows[:3])
    return f"In {full} of {len(rows)} languages every spelling reads back. The lowest are {low}."


def headline(data) -> str:
    """The round-trip sentence of docs/index.md."""
    rows = data["rows"]
    spellings = sum(row["spellings"] for row in rows)
    failures = sum(row["failures"] for row in rows)
    return (f"Of {spellings} spellings that `spell` writes in the {len(rows)} languages that numtag also reads, "
            f"{spellings - failures} ({100 * (spellings - failures) / spellings:.1f} %) read back to the same value.")


def draw(fig, theme, data):
    ax = fig.subplots()
    rows = data["rows"]
    ax.barh([row["lang"] for row in rows], [row["share"] for row in rows], color=theme["series"][0])
    for index, row in enumerate(rows):
        ax.text(row["share"] + 0.5, index, f"{row['share']:.1f}", va="center", fontsize=7, color=theme["muted"])
    ax.set_xlim(0, 108)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.tick_params(axis="y", labelsize=7)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Spellings that read back to the same value (%)")
    ax.set_title("Round trip per language, all categories")


def main() -> int:
    fresh = data()
    return command(__file__, draw, fresh, {"docs/round-trip.md": [image("roundtrip", alt(fresh))],
                                           "docs/index.md": [sentence(headline(fresh))]}, height=7.5)


if __name__ == "__main__":
    sys.exit(main())
