import re

# A deliberately simple check: local part, one "@", and a dotted domain.
# This is not full RFC 5322 compliance -- just enough to reject malformed input.
ADDRESS_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def parse_recipient(address: str) -> tuple[str, str] | None:
    """Return (local_part, normalized_domain) or None if the address is malformed."""
    if not address or not ADDRESS_PATTERN.match(address):
        return None

    local_part, domain = address.rsplit("@", 1)
    return local_part.lower(), domain.lower()
