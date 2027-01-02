import asyncio

from app.services import monitor


def fake_lookup(host, port):
    # made-up answer: one public address and one local address
    return [
        (None, None, None, None, ("20.207.73.82", 0)),
        (None, None, None, None, ("127.0.0.1", 0)),
    ]


def test_mixed_addresses_are_blocked(monkeypatch):
    monkeypatch.setattr(monitor.socket, "getaddrinfo", fake_lookup)

    assert monitor.is_public_url("https://tricky.example") is False


def test_check_api_blocks_localhost():
    result = asyncio.run(monitor.check_api("http://127.0.0.1:8000"))

    assert result["status"] == "invalid_url"
    assert result["status_code"] is None
    assert result["error"] == "Local and private network addresses are not allowed"
