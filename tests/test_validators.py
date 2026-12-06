from src.utils.validators import parse_recipient


def test_valid_address():
    assert parse_recipient("Alice@Example.COM") == ("alice", "example.com")


def test_missing_at_sign():
    assert parse_recipient("not-an-email") is None


def test_missing_domain():
    assert parse_recipient("alice@") is None


def test_missing_local_part():
    assert parse_recipient("@example.com") is None


def test_domain_without_dot():
    assert parse_recipient("alice@localhost") is None


def test_empty_string():
    assert parse_recipient("") is None
