"""Arithmetic on digit strings.

A magnitude is a string of ASCII digits with no sign. A ``Rational`` is a sign, a numerator and a
denominator, each a magnitude. No value passes through ``float``, so no value has a rounding error.
Python limits the length of an ``int`` that it reads or writes. A longer sum, difference or product
works on groups of ``_WIDTH`` digits, so its time is linear in the longer operand.
``divide_whole`` uses Python ``int`` for a magnitude within that limit of the process.
"""
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import zip_longest

_SHORT = sys.int_info.str_digits_check_threshold  # up to here ``int`` and ``str`` work under every limit of the process
_WIDTH = 100
_BASE = 10 ** _WIDTH


def normalise(a: str) -> str:
    """``a`` without leading zeros; the empty string is zero."""
    return a.lstrip("0") or "0"


def compare(a: str, b: str) -> int:
    """-1, 0 or 1 as magnitude ``a`` is less than, equal to or more than ``b``."""
    a, b = normalise(a), normalise(b)
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    if a == b:
        return 0
    return -1 if a < b else 1


def _limbs(a: str) -> list[int]:
    """``a`` in base ``_BASE``, least significant first."""
    return [int(a[max(end - _WIDTH, 0):end]) for end in range(len(a), 0, -_WIDTH)]


def _carried(columns: Iterable[int]) -> str:
    """The magnitude of a number in base ``_BASE`` whose columns, least significant first, hold whole numbers of any size."""
    limbs, carry = [], 0
    for column in columns:
        carry, limb = divmod(carry + column, _BASE)
        limbs.append(limb)
    return normalise(str(carry) + "".join(f"{limb:0{_WIDTH}}" for limb in reversed(limbs)))


def add(a: str, b: str) -> str:
    """The sum of two magnitudes."""
    if len(a) + len(b) <= _SHORT:
        return str(int(a) + int(b))
    return _carried(x + y for x, y in zip_longest(_limbs(a), _limbs(b), fillvalue=0))


def subtract(a: str, b: str) -> str:
    """``a - b`` for magnitudes with ``a >= b``."""
    if compare(a, b) < 0:
        raise ValueError(f"{a} - {b} is negative")
    if len(a) + len(b) <= _SHORT:
        return str(int(a) - int(b))
    return _carried(x - y for x, y in zip_longest(_limbs(a), _limbs(b), fillvalue=0))


def multiply(a: str, b: str) -> str:
    """The product of two magnitudes."""
    if len(a) + len(b) <= _SHORT:
        return str(int(a) * int(b))
    x, y = _limbs(a), _limbs(b)
    columns = [0] * (len(x) + len(y))
    for i, dx in enumerate(x):
        for j, dy in enumerate(y):
            columns[i + j] += dx * dy
    return _carried(columns)


def shift(a: str, places: int) -> str:
    """``a`` times ten to the power ``places``: zeros appended."""
    a = normalise(a)
    return a if a == "0" else a + "0" * places


def divide_whole(a: str, b: str) -> tuple[str, str]:
    """Quotient and remainder of magnitude ``a`` by magnitude ``b``."""
    a, b = normalise(a), normalise(b)
    if b == "0":
        raise ZeroDivisionError(f"{a} / 0")
    if b.rstrip("0") == "1":
        # a power of ten cuts the digits: the quotient is the head, the remainder the tail
        places = len(b) - 1
        cut = max(len(a) - places, 0)
        return a[:cut] or "0", normalise(a[cut:])
    limit = sys.get_int_max_str_digits()  # a host program may lower it; 0 means no limit
    if not limit or (len(a) <= limit and len(b) <= limit):
        quotient, remainder = divmod(int(a), int(b))
        return str(quotient), str(remainder)
    quotient, remainder = [], "0"
    for c in a:
        remainder = normalise(remainder + c)
        digit = 0
        while compare(remainder, b) >= 0:
            remainder = subtract(remainder, b)
            digit += 1
        quotient.append(str(digit))
    return normalise("".join(quotient)), remainder


def gcd(a: str, b: str) -> str:
    """The greatest common divisor of two magnitudes, by Euclid's algorithm."""
    a, b = normalise(a), normalise(b)
    while b != "0":
        a, b = b, divide_whole(a, b)[1]
    return a


def _power_of_ten_exponent(denominator: str) -> int | None:
    """The least ``k`` with ``denominator`` dividing ``10**k``, or None."""
    twos = fives = 0
    while denominator != "1":
        half, rest = divide_whole(denominator, "2")
        if rest == "0":
            denominator, twos = half, twos + 1
            continue
        fifth, rest = divide_whole(denominator, "5")
        if rest != "0":
            return None
        denominator, fives = fifth, fives + 1
    return max(twos, fives)


@dataclass(frozen=True)
class Rational:
    """An exact signed value: ``-numerator/denominator`` when ``negative``."""
    numerator: str
    denominator: str = "1"
    negative: bool = False

    @classmethod
    def from_decimal(cls, whole: str, fraction: str = "") -> "Rational":
        """The value written ``whole.fraction``."""
        return cls(normalise(whole + fraction), shift("1", len(fraction)))

    def is_whole(self) -> bool:
        return divide_whole(self.numerator, self.denominator)[1] == "0"

    def is_zero(self) -> bool:
        return normalise(self.numerator) == "0"

    def __add__(self, other: "Rational") -> "Rational":
        left = multiply(self.numerator, other.denominator)
        right = multiply(other.numerator, self.denominator)
        denominator = multiply(self.denominator, other.denominator)
        if self.negative == other.negative:
            return Rational(add(left, right), denominator, self.negative)
        if compare(left, right) >= 0:
            return Rational(subtract(left, right), denominator, self.negative)
        return Rational(subtract(right, left), denominator, other.negative)

    def __mul__(self, other: "Rational") -> "Rational":
        return Rational(multiply(self.numerator, other.numerator),
                        multiply(self.denominator, other.denominator),
                        self.negative != other.negative)

    def __neg__(self) -> "Rational":
        return Rational(self.numerator, self.denominator, not self.negative)

    def scaled(self, places: int) -> "Rational":
        """This value times ten to the power ``places``."""
        return Rational(shift(self.numerator, places), self.denominator, self.negative)

    def canonical(self) -> str:
        """The canonical string: a whole number, a decimal or a fraction in
        lowest terms, with no "-0"."""
        denominator = normalise(self.denominator)
        if denominator.rstrip("0") == "1":
            # A power of ten: place the point, in time linear in the digits.
            places = len(denominator) - 1
            written = normalise(self.numerator).rjust(places + 1, "0")
            whole, fraction = written[:len(written) - places], written[len(written) - places:].rstrip("0")
            sign = "-" if self.negative and (whole != "0" or fraction) else ""
            return f"{sign}{whole}.{fraction}" if fraction else sign + whole
        common = gcd(self.numerator, self.denominator)
        numerator = divide_whole(self.numerator, common)[0]
        denominator = divide_whole(self.denominator, common)[0]
        sign = "-" if self.negative and numerator != "0" else ""
        places = _power_of_ten_exponent(denominator)
        if places is None:
            return f"{sign}{numerator}/{denominator}"
        digits = multiply(numerator, divide_whole(shift("1", places), denominator)[0])
        if places == 0:
            return sign + digits
        # In lowest terms with the least power of ten, the last digit is never 0.
        digits = digits.rjust(places + 1, "0")
        return f"{sign}{digits[:-places]}.{digits[-places:]}"
