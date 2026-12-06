import re

# Simple syntax check: local part, one "@", and a dotted domain.
ADDRESS_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def parse_recipient(address: str) -> tuple[str, str] | None:
    """Return (local_part, domain) lowercased, or None if malformed."""
    if not address or not ADDRESS_PATTERN.match(address):
        return None

    local_part, domain = address.rsplit("@", 1)
    return local_part.lower(), domain.lower()
