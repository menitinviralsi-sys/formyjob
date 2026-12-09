from __future__ import annotations

import ipaddress

from fastapi import Request

from app.core.config import Settings


class ClientIPError(ValueError):
    """Raised when a trustworthy client IP cannot be resolved."""


class ClientIPUnavailable(ClientIPError):
    """Raised when no trusted client IP value is available."""


class ClientIPInvalid(ClientIPError):
    """Raised when an IP value is malformed or ambiguous."""


class ClientIPUntrustedPeer(ClientIPError):
    """Raised when a request did not arrive through an allowed proxy."""


def _parse_ip(value: str) -> str:
    candidate = value.strip()
    if not candidate or "," in candidate or any(character.isspace() for character in candidate):
        raise ClientIPInvalid("Client IP must contain exactly one address")
    try:
        address = ipaddress.ip_address(candidate)
    except ValueError as exc:
        raise ClientIPInvalid("Client IP is not a valid address") from exc
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped is not None:
        address = address.ipv4_mapped
    return str(address)


def _peer_ip(request: Request) -> str:
    if request.client is None:
        raise ClientIPUnavailable("Request peer address is unavailable")
    return _parse_ip(request.client.host)


def _trusted_networks(
    settings: Settings,
) -> tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...]:
    networks: list[ipaddress.IPv4Network | ipaddress.IPv6Network] = []
    for raw_value in settings.trusted_proxy_ips.split(","):
        value = raw_value.strip()
        if not value:
            continue
        try:
            networks.append(ipaddress.ip_network(value, strict=False))
        except ValueError as exc:
            raise ClientIPInvalid("TRUSTED_PROXY_IPS contains an invalid network") from exc
    return tuple(networks)


def _peer_is_trusted(
    peer: str,
    networks: tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...],
) -> bool:
    address = ipaddress.ip_address(peer)
    return any(address in network for network in networks)


def resolve_client_ip(request: Request, settings: Settings) -> str:
    """Resolve the client IP from an explicitly configured trusted edge.

    ``direct`` uses the socket peer. ``cloudflare`` accepts only the single-value
    ``CF-Connecting-IP`` header that Cloudflare writes and overwrites in front of
    Render. ``X-Forwarded-For`` is never consulted because Render appends to a
    caller-controlled chain instead of replacing it.
    """

    if settings.client_ip_source == "direct":
        return _peer_ip(request)

    networks = _trusted_networks(settings)
    if networks:
        peer = _peer_ip(request)
        if not _peer_is_trusted(peer, networks):
            raise ClientIPUntrustedPeer(
                "Request did not arrive through a trusted proxy"
            )

    header_values = request.headers.getlist(settings.client_ip_header)
    if not header_values:
        if settings.client_ip_require_header:
            raise ClientIPUnavailable("Trusted client IP header is missing")
        return _peer_ip(request)
    if len(header_values) != 1:
        raise ClientIPInvalid("Trusted client IP header must occur exactly once")
    return _parse_ip(header_values[0])
