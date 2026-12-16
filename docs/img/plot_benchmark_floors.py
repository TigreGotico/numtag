"""Draw the read floors of the public benchmark for the leader languages, from tests/hf_benchmark_floor.json.

usage: python docs/img/plot_benchmark_floors.py [--check]
--check compares docs/img/benchmark-floors.json and the numbers on docs/index.md with a fresh read.

A floor is the lowest share of rows of one group (language, kind, tier) that CI accepts.
The bar of a language is the row-weighted mean of the floors of its read groups in one tier.
The tick label gives the gold row count, because a small gold set gives a weak 100 %.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]
from plot_style import save  # noqa: E402

STEM = HERE / "benchmark-floors"
PAGE = ROOT / "docs" / "index.md"
#: The leader languages in the order of the docs standard, as the benchmark names them.
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr", "it", "de", "nl", "da", "kab", "hi", "bn", "mwr"]


def silver_sources() -> dict:
    """Source fields that start with SILVER, and source fields that cite a source and mark one part SILVER,
    each with the count of lexicons that have one."""
    counts = {"silver": 0, "silver_lexicons": 0, "part_silver": 0, "part_silver_lexicons": 0}

    def walk(item, found):
        if isinstance(item, dict):
            source = item.get("source")
            if isinstance(source, str) and "SILVER" in source:
                found["silver" if source.startswith("SILVER") else "part_silver"] += 1
            for value in item.values():
                walk(value, found)
        elif isinstance(item, list):
            for value in item:
                walk(value, found)

    for path in sorted((ROOT / "numtag" / "lexicon").glob("*.json")):
        found = {"silver": 0, "part_silver": 0}
        walk(json.loads(path.read_text(encoding="utf-8")), found)
        for key, count in found.items():
            counts[key] += count
            counts[f"{key}_lexicons"] += count > 0
    return counts


def data() -> dict:
    import numtag

    config = json.loads((ROOT / "tests" / "hf_benchmark_floor.json").read_text(encoding="utf-8"))
    floors, counts = config["floors"], config["rows"]
    rows = []
    for lang in LEADERS:
        row = {"lang": lang}
        for tier in ("gold", "silver"):
            groups = [g for g in floors if g.startswith(f"read {lang} ") and g.endswith(f" {tier}")]
            total = sum(counts[g] for g in groups)
            row[tier] = round(100 * sum(floors[g] * counts[g] for g in groups) / total, 1) if total else None
            row[f"{tier}_rows"] = total
        rows.append(row)
    read = [g for g in floors if g.startswith("read ")]
    return {
        "repo": config["repo"], "revision": config["revision"], "rows": rows,
        "read_rows": {tier: sum(counts[g] for g in read if g.endswith(f" {tier}")) for tier in ("gold", "silver")},
        **silver_sources(), "lexicons": len(list((ROOT / "numtag" / "lexicon").glob("*.json"))),
        "no_writer": sorted(set(numtag.languages()) - set(numtag.writer_languages())),
        "no_reader": sorted(set(numtag.writer_languages()) - set(numtag.languages())),
    }


def alt(data) -> str:
    low = min((row for row in data["rows"] if row["gold"] is not None), key=lambda row: row["gold"])
    full = sum(row["gold"] == 100 for row in data["rows"])
    return (f"Read floors on the public benchmark: {full} of {len(data['rows'])} leader languages have a gold floor "
            f"of 100 %. The lowest gold floor is {low['lang']} at {low['gold']} %.")


def facts(data) -> list[str]:
    """The sentences of docs/index.md that hold numbers from this data."""
    rows = data["read_rows"]
    return [
        f"The benchmark has {rows['gold']} gold rows and {rows['silver']} silver rows for reading.",
        f"{data['silver']} source fields in {data['silver_lexicons']} of the {data['lexicons']} lexicons are SILVER: "
        "no saved source gives the word or rule.",
        f"A further {data['part_silver']} source fields in {data['part_silver_lexicons']} lexicons cite a source "
        "and mark one part SILVER.",
        *([f"{len(data['no_writer'])} lexicons have no writer: " + ", ".join(data["no_writer"]) + "."] if data["no_writer"] else []),
        f"{len(data['no_reader'])} lexicons have no reader: " + ", ".join(data["no_reader"]) + ".",
    ]


def draw(fig, theme, data):
    ax = fig.subplots()
    rows = data["rows"][::-1]
    height = 0.38
    for offset, tier, colour in ((height / 2, "gold", theme["series"][0]), (-height / 2, "silver", theme["series"][1])):
        positions = [index + offset for index in range(len(rows))]
        values = [row[tier] or 0 for row in rows]
        ax.barh(positions, values, height=height, color=colour, label=tier)
        for position, row in zip(positions, rows):
            label = "no rows" if row[tier] is None else f"{row[tier]:.1f}"
            ax.text((row[tier] or 0) + 1, position, label, va="center", fontsize=7, color=theme["muted"])
    ax.set_yticks(range(len(rows)), [f"{row['lang']} ({row['gold_rows']} gold rows)" for row in rows])
    ax.set_xlim(0, 128)
    ax.set_xticks(range(0, 101, 20))
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.tick_params(axis="y", labelsize=8)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="center right", fontsize=8)
    ax.set_xlabel("Read floor that CI enforces, row-weighted over the kinds (%)")
    ax.set_title("Public benchmark, leader languages: read floors")


def main() -> int:
    fresh = data()
    if "--check" in sys.argv:
        stale = ["docs/img/benchmark-floors.json"] if json.loads(STEM.with_suffix(".json").read_text(encoding="utf-8")) != fresh else []
        page = PAGE.read_text(encoding="utf-8")
        stale += ["docs/index.md"] if any(text not in page for text in [f"![{alt(fresh)}](", *facts(fresh)]) else []
        for path in stale:
            print(f"{path} differs from the data: run python docs/img/plot_benchmark_floors.py")
        return int(bool(stale))
    save(str(STEM), draw, fresh, height=6.0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
