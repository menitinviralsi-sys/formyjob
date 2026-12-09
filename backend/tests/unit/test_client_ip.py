import pytest
from starlette.requests import Request

from app.core.client_ip import (
    ClientIPInvalid,
    ClientIPUnavailable,
    ClientIPUntrustedPeer,
    resolve_client_ip,
)
from app.core.config import Settings


def _request(
    headers: dict[str, str] | None = None,
    client: tuple[str, int] | None = ("203.0.113.10", 54321),
) -> Request:
    raw_headers = [
        (name.lower().encode("latin-1"), value.encode("latin-1"))
        for name, value in (headers or {}).items()
    ]
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "https",
        "path": "/api/v1/registration/otp/request",
        "raw_path": b"/api/v1/registration/otp/request",
        "query_string": b"",
        "root_path": "",
        "headers": raw_headers,
        "client": client,
        "server": ("testserver", 443),
    }
    return Request(scope)


def _settings(**overrides) -> Settings:
    values = {
        "database_url": "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        "app_env": "test",
        "client_ip_source": "cloudflare",
        "client_ip_require_header": True,
    }
    values.update(overrides)
    return Settings(**values)


def test_direct_mode_uses_socket_peer_and_ignores_forwarded_headers():
    settings = _settings(client_ip_source="direct", client_ip_require_header=False)
    request = _request(
        headers={
            "CF-Connecting-IP": "198.51.100.20",
            "X-Forwarded-For": "198.51.100.30, 10.0.0.1",
        }
    )

    assert resolve_client_ip(request, settings) == "203.0.113.10"


def test_cloudflare_mode_uses_single_value_header():
    settings = _settings()
    request = _request(headers={"CF-Connecting-IP": "198.51.100.20"})

    assert resolve_client_ip(request, settings) == "198.51.100.20"


def test_cloudflare_mode_ignores_x_forwarded_for():
    settings = _settings()
    request = _request(headers={"X-Forwarded-For": "198.51.100.30, 10.0.0.1"})

    with pytest.raises(ClientIPUnavailable):
        resolve_client_ip(request, settings)


def test_cloudflare_mode_prefers_cloudflare_header_over_x_forwarded_for():
    settings = _settings()
    request = _request(
        headers={
            "CF-Connecting-IP": "198.51.100.20",
            "X-Forwarded-For": "203.0.113.99, 10.0.0.1",
        }
    )

    assert resolve_client_ip(request, settings) == "198.51.100.20"


def test_cloudflare_header_lookup_is_case_insensitive():
    settings = _settings()
    request = _request(headers={"cf-connecting-ip": "198.51.100.20"})

    assert resolve_client_ip(request, settings) == "198.51.100.20"


def test_duplicate_cloudflare_headers_are_rejected():
    settings = _settings()
    request = _request(headers={"CF-Connecting-IP": "198.51.100.20"})
    scope = dict(request.scope)
    scope["headers"] = [
        *request.scope["headers"],
        (b"cf-connecting-ip", b"203.0.113.99"),
    ]

    with pytest.raises(ClientIPInvalid):
        resolve_client_ip(Request(scope), settings)


def test_cloudflare_mode_rejects_multi_value_header():
    settings = _settings()
    request = _request(headers={"CF-Connecting-IP": "198.51.100.20, 10.0.0.1"})

    with pytest.raises(ClientIPInvalid):
        resolve_client_ip(request, settings)


def test_cloudflare_mode_rejects_malformed_header():
    settings = _settings()
    request = _request(headers={"CF-Connecting-IP": "not-an-ip"})

    with pytest.raises(ClientIPInvalid):
        resolve_client_ip(request, settings)


def test_cloudflare_mode_normalizes_ipv4_mapped_ipv6():
    settings = _settings()
    request = _request(headers={"CF-Connecting-IP": "::ffff:198.51.100.20"})

    assert resolve_client_ip(request, settings) == "198.51.100.20"


def test_cloudflare_mode_accepts_ipv6():
    settings = _settings()
    request = _request(headers={"CF-Connecting-IP": "2001:db8::10"})

    assert resolve_client_ip(request, settings) == "2001:db8::10"


def test_cloudflare_mode_falls_back_to_peer_when_header_is_optional():
    settings = _settings(client_ip_require_header=False)
    request = _request()

    assert resolve_client_ip(request, settings) == "203.0.113.10"


def test_cloudflare_mode_rejects_untrusted_peer_when_allowlist_is_configured():
    settings = _settings(trusted_proxy_ips="10.0.0.0/8")
    request = _request(headers={"CF-Connecting-IP": "198.51.100.20"})

    with pytest.raises(ClientIPUntrustedPeer):
        resolve_client_ip(request, settings)


def test_cloudflare_mode_accepts_trusted_peer_when_allowlist_is_configured():
    settings = _settings(trusted_proxy_ips="10.0.0.0/8")
    request = _request(
        headers={"CF-Connecting-IP": "198.51.100.20"},
        client=("10.1.2.3", 54321),
    )

    assert resolve_client_ip(request, settings) == "198.51.100.20"


def test_missing_socket_peer_is_rejected_in_direct_mode():
    settings = _settings(client_ip_source="direct", client_ip_require_header=False)
    request = _request(client=None)

    with pytest.raises(ClientIPUnavailable):
        resolve_client_ip(request, settings)


def test_invalid_trusted_proxy_network_is_rejected():
    with pytest.raises(ValueError, match="TRUSTED_PROXY_IPS"):
        _settings(trusted_proxy_ips="not-a-network")
