"""Refuse to store fewer rows for a language than the stored count file has."""
import sys


def refuse_fewer(stored: dict[str, int], fresh: dict[str, int], allowed: list[str]) -> None:
    """Exit when a language that is not in ``allowed`` lost rows. Both dicts are {language: number of rows}."""
    lost = [f"{lang} has {fresh.get(lang, 0)} rows, and {n} are stored" for lang, n in sorted(stored.items())
            if fresh.get(lang, 0) < n and lang not in allowed]
    if lost:
        lost.append("Restore the rows. If the loss is on purpose, run it again with --allow-fewer and the language.")
        sys.exit("\n".join(lost))
