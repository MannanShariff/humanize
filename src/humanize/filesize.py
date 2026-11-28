"""Bits and bytes related humanization."""

from __future__ import annotations

__lazy_modules__ = {"humanize.i18n"}

from humanize.i18n import _gettext as _
from humanize.i18n import _gettext_noop as N_

suffixes = {
    "decimal": (
        N_("kB"),
        N_("MB"),
        N_("GB"),
        N_("TB"),
        N_("PB"),
        N_("EB"),
        N_("ZB"),
        N_("YB"),
        N_("RB"),
        N_("QB"),
    ),
    "binary": (
        N_("KiB"),
        N_("MiB"),
        N_("GiB"),
        N_("TiB"),
        N_("PiB"),
        N_("EiB"),
        N_("ZiB"),
        N_("YiB"),
        N_("RiB"),
        N_("QiB"),
    ),
    "gnu": "KMGTPEZYRQ",
}


def naturalsize(
    value: float | str,
    binary: bool = False,
    gnu: bool = False,
    format: str = "%.1f",
) -> str:
    """Format a number of bytes like a human-readable filesize (e.g. 10 kB).

    By default, decimal suffixes (kB, MB) are used.

    Non-GNU modes are compatible with jinja2's `filesizeformat` filter.

    Examples:
        ```pycon
        >>> naturalsize(3000000)
        '3.0 MB'
        >>> naturalsize(300, False, True)
        '300B'
        >>> naturalsize(3000, False, True)
        '2.9K'
        >>> naturalsize(3000, False, True, "%.3f")
        '2.930K'
        >>> naturalsize(3000, True)
        '2.9 KiB'
        >>> naturalsize(10**28)
        '10.0 RB'
        >>> naturalsize(10**34 * 3)
        '30000.0 QB'
        >>> naturalsize(-4096, True)
        '-4.0 KiB'

        ```

    Args:
        value (int, float, str): Integer to convert.
        binary (bool): If `True`, uses binary suffixes (KiB, MiB) with base
            2<sup>10</sup> instead of 10<sup>3</sup>.
        gnu (bool): If `True`, the binary argument is ignored and GNU-style
            (`ls -sh` style) prefixes are used (K, M) with the 2**10 definition.
        format (str): Custom formatter.

    Returns:
        str: Human readable representation of a filesize.
    """
    if gnu:
        suffix = suffixes["gnu"]
    elif binary:
        suffix = suffixes["binary"]
    else:
        suffix = suffixes["decimal"]

    base = 1024 if (gnu or binary) else 1000
    bytes_ = float(value)
    abs_bytes = abs(bytes_)

    if abs_bytes == 1 and not gnu:
        return _("%d Byte") % int(bytes_)

    if abs_bytes < base:
        return f"{int(bytes_)}B" if gnu else _("%d Bytes") % int(bytes_)

    from math import log

    exp = int(min(log(abs_bytes, base), len(suffix)))
    # The suffix is chosen from the unrounded byte count, but `format` rounds the
    # mantissa afterward; rounding can push it up to `base` (e.g. 999999 is
    # 999.999 kB, which formats to "1000.0 kB"). When that happens and a larger
    # suffix is available, step up one suffix so the result reads "1.0 MB".
    if exp < len(suffix) and abs(float(format % (abs_bytes / (base**exp)))) >= base:
        exp += 1
    space = "" if gnu else " "
    ret: str = format % (bytes_ / (base**exp)) + space + _(suffix[exp - 1])
    return ret


def _unit_multipliers() -> dict[str, int]:
    """Map each lower-cased size unit to its number of bytes."""
    units = {"": 1, "b": 1, "byte": 1, "bytes": 1}
    for exp, unit in enumerate(suffixes["decimal"], start=1):
        units[unit.lower()] = 1000**exp
    for exp, unit in enumerate(suffixes["binary"], start=1):
        units[unit.lower()] = 1024**exp
    return units


def parse_size(text: str) -> int:
    """Parse a human-readable filesize (e.g. "1.5 MB") into a number of bytes.

    This is the reverse of `naturalsize`. Decimal units (kB, MB, GB, TB, ...)
    are powers of 1000 and binary units (KiB, MiB, GiB, TiB, ...) are powers of
    1024. Units are case-insensitive, the space between the number and the unit
    is optional, and a bare number is read as bytes. Fractional results are
    rounded to the nearest whole byte.

    Examples:
        ```pycon
        >>> parse_size("1.5 MB")
        1500000
        >>> parse_size("300 kB")
        300000
        >>> parse_size("2 GiB")
        2147483648
        >>> parse_size("512 B")
        512
        >>> parse_size("4096")
        4096

        ```

    Args:
        text (str): The filesize to parse.

    Returns:
        int: The number of bytes.

    Raises:
        ValueError: If `text` is not a filesize that can be read.
    """
    import re
    from decimal import Decimal

    match = (
        re.fullmatch(r"\s*([+-]?(?:\d+\.?\d*|\.\d+))\s*([a-z]*)\s*", text, re.I)
        if isinstance(text, str)
        else None
    )
    if match is None:
        msg = f"Could not parse size: {text!r}"
        raise ValueError(msg)
    number, unit = match.groups()
    multiplier = _unit_multipliers().get(unit.lower())
    if multiplier is None:
        msg = f"Unknown size unit {unit!r} in {text!r}"
        raise ValueError(msg)
    return int(round(Decimal(number) * multiplier))
