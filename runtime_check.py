"""Runtime Python version check (no pyintellicenter imports)."""

import sys

MIN_PYTHON = (3, 12)


def python_version_ok() -> bool:
    return sys.version_info >= MIN_PYTHON


def python_version_notice() -> str:
    running = f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}'
    return (
        f'Pentair IntelliCenter requires Python 3.12+ on the PG3 host (running {running}). '
        'Upgrade the PG3 Python runtime, reinstall this Node Server, then restart.'
    )
