"""Write docs/rulings.md, the list of the reading rules, from the headings of the pages that hold them.

usage: python scripts/rulings.py [--check]
Each "## " heading of docs/reading-rules.md and of a page of docs/languages/ is a rule, apart from the headings in
OTHER. The pages stand in the order of docs/index.md. --check writes nothing and exits 1 when the page differs.
"""
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
PAGE = DOCS / "rulings.md"
#: The headings of a page of a language that name a list, a score or a file and no rule.
OTHER = {"Words", "Limits", "What the lexicon reads", "The settings", "Word lists", "Known defects", "Examples from the gold rows",
         "Two lexicons, one grammar"}
HEAD = """# Rulings

<!-- agent-hint
covers: Where each reading rule is: a link to its section, for each page that holds rules.
source: docs/reading-rules.md, docs/languages/*.md
generated: yes, by scripts/rulings.py; do not edit by hand
verify: python scripts/rulings.py --check
see: reading-rules.md, number-scale.md, languages/index.md
-->

A ruling is a decided reading of a number phrase. This page links each section that holds a reading rule. The rules of one language are on its page, and the rules that hold in more than one language are in [reading-rules.md](reading-rules.md).
"""
FOOT = "\n---\n[← Where a number starts and ends](reading-rules.md) · [Home](index.md) · [Benchmarks →](benchmarks.md)\n"


def anchor(heading: str) -> str:
    """The id that GitHub gives a heading."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def render() -> str:
    pages = re.findall(r"^\| \[[^]]*\]\(((?:reading-rules|languages/(?!index)[\w-]+)\.md)\)",
                       (DOCS / "index.md").read_text(encoding="utf-8"), re.M)
    parts = [HEAD]
    for page in pages:
        text = (DOCS / page).read_text(encoding="utf-8")
        rules = [heading for heading in re.findall(r"^## (.+)$", text, re.M) if heading not in OTHER]
        if rules:
            title = re.search(r"^# (.+)$", text, re.M)[1]
            parts.append(f"## {title}\n\n" + "".join(f"- [{rule}]({page}#{anchor(rule)})\n" for rule in rules))
    return "\n".join(parts) + FOOT


def main() -> int:
    fresh = render()
    if "--check" not in sys.argv:
        PAGE.write_text(fresh, encoding="utf-8")
        return 0
    if PAGE.read_text(encoding="utf-8") == fresh:
        return 0
    print("docs/rulings.md differs from the headings: run python scripts/rulings.py")
    return 1


if __name__ == "__main__":
    sys.exit(main())
