"""Main package for humanize."""

from __future__ import annotations

__lazy_modules__ = {
    "humanize._version",
    "humanize.filesize",
    "humanize.i18n",
    "humanize.lists",
    "humanize.number",
    "humanize.time",
}

from humanize.filesize import naturalsize, parse_size
from humanize.i18n import activate, deactivate, decimal_separator, thousands_separator
from humanize.lists import natural_list
from humanize.number import (
    apnumber,
    clamp,
    compact_number,
    fractional,
    intcomma,
    intword,
    metric,
    ordinal,
    percentage,
    pluralize,
    roman,
    scientific,
)
from humanize.time import (
    naturaldate,
    naturalday,
    naturaldelta,
    naturaltime,
    precisedelta,
    short_duration,
)

from ._version import __version__

__all__ = [
    "__version__",
    "activate",
    "apnumber",
    "clamp",
    "compact_number",
    "deactivate",
    "decimal_separator",
    "fractional",
    "intcomma",
    "intword",
    "metric",
    "natural_list",
    "naturaldate",
    "naturalday",
    "naturaldelta",
    "naturalsize",
    "naturaltime",
    "ordinal",
    "parse_size",
    "percentage",
    "pluralize",
    "precisedelta",
    "roman",
    "scientific",
    "short_duration",
    "thousands_separator",
]
