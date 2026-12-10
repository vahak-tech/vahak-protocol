"""PROTOCOL_VERSION is MAJOR.MINOR and is separate from the package version.

A new optional field, endpoint or command type bumps the minor. Anything else
bumps the major. 2.0 is the first released version: the sandbox amendment
changed the meaning of a grant's ``instruction`` from the first draft's 1.0.
"""

PROTOCOL_VERSION = "2.1"
PROTOCOL_HEADER = "X-Vahak-Protocol"


def parse_version(value: str) -> tuple[int, int]:
    major, sep, minor = value.partition(".")
    if (
        not sep
        or not (major.isascii() and major.isdigit())
        or not (minor.isascii() and minor.isdigit())
    ):
        raise ValueError(f"not a MAJOR.MINOR version: {value!r}")
    return int(major), int(minor)


def is_compatible(value: str, minimum: str, maximum: str) -> bool:
    """True if ``value`` is within the range a server supports."""
    try:
        version = parse_version(value)
    except ValueError:
        return False
    return parse_version(minimum) <= version <= parse_version(maximum)
