import re

def parse_reminder(text: str):
    """
    Extract task and delay from reminder text.

    Example:
    'remind me to test system in 10 seconds'
    -> ("test system", 10)
    """

    text = text.lower()

    pattern = r"remind me to (.+?) in (\d+)\s*(second|seconds|minute|minutes|hour|hours)"
    match = re.search(pattern, text)

    if not match:
        return None

    task = match.group(1).strip()
    amount = int(match.group(2))
    unit = match.group(3)

    if "second" in unit:
        delay = amount
    elif "minute" in unit:
        delay = amount * 60
    elif "hour" in unit:
        delay = amount * 3600
    else:
        return None

    return task, delay