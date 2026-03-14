# sentri_core/time_parser.py

import dateparser
from datetime import datetime


def parse_natural_time(text: str):
    """
    Converts natural language time into structured datetime.
    Returns datetime object or None.
    """

    dt = dateparser.parse(
        text,
        settings={
            "PREFER_DATES_FROM": "future",
            "RELATIVE_BASE": datetime.now(),
        },
    )

    return dt