"""The boundary to Python numbers: the only module that turns a digit string into an ``int`` or a ``float``,
or a Python number into a digit string. The rest of the package keeps a value as a digit string."""
import math
import sys
from decimal import Decimal
from fractions import Fraction
from typing import Optional, Union


def to_number(value: str, is_fraction: bool) -> Optional[Union[int, float]]:
    """The ``int`` or ``float`` of a canonical value string. Read ``NumberMention.number``."""
    whole = value.lstrip("-").split(".")[0].split("/")[0]
    if len(whole) > sys.get_int_max_str_digits() > 0:
        return None
    if "/" not in value and "." not in value:
        return int(value)
    try:
        exact = Fraction(value)
    except ValueError:  # more digits than int() reads
        return None
    try:
        approx = float(exact)
    except OverflowError:
        approx = math.inf
    if exact.denominator == 1 or (is_fraction and approx.is_integer() and abs(exact) >= 1):
        return int(exact)
    if approx.is_integer() or math.isinf(approx):
        rounded = (2 * abs(exact.numerator) + exact.denominator) // (2 * exact.denominator)
        return -rounded if exact < 0 else rounded
    return approx


def digit_string(value: Union[int, float, Decimal]) -> str:
    """The canonical digit string of a number: 21 is "21", 2.50 is "2.5", 1e-05 is "0.00001"."""
    if isinstance(value, int):
        return str(value)
    text = format(Decimal(repr(value)) if isinstance(value, float) else value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text == "-0" else text
