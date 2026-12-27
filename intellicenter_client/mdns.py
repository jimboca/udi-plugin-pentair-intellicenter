"""Parse Plugins BONJOUR replies for IntelliCenter panels.

Discovery uses ``poly.bonjour()``. PG3 / eisy-ui browse for about 10 seconds
and reply with ``{command: 'bonjour', mdns: [services]}``. The plugin does
not bind UDP 5353.
"""

from __future__ import annotations

from typing import Any, Mapping

# PG3 waits about 10s. Leave a few seconds for the MQTT reply.
BONJOUR_WAIT_SEC = 15.0
# Panel advertises ``_http._tcp`` (seen as IntelliCenter Pentair ...).
# ``_pentair._tcp`` is the fallback browse if HTTP finds no match.
BROWSE_TYPES = ('http', 'pentair')

_SERVICE_KEYS = ('name', 'port', 'host', 'fqdn', 'addresses', 'fullname')


def unwrap_services(payload: Any) -> list[dict]:
    """Accept a PG3 ``{mdns: [...]}`` reply, a list, or one service dict."""
    if payload is None:
        return []
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if isinstance(payload, Mapping):
        for key in ('mdns', 'services', 'bonjour'):
            inner = payload.get(key)
            if isinstance(inner, list):
                return [item for item in inner if isinstance(item, dict)]
        if any(key in payload for key in _SERVICE_KEYS):
            return [dict(payload)]
    return []


def is_intellicenter_service(item: Mapping[str, Any]) -> bool:
    """Match pyintellicenter: name starts with pentair or contains intellicenter."""
    blob = ' '.join(
        str(item.get(key) or '')
        for key in ('name', 'fqdn', 'fullname', 'host')
    ).casefold()
    if not blob.strip():
        txt = item.get('txt')
        if isinstance(txt, Mapping):
            blob = ' '.join(str(v) for v in txt.values()).casefold()
    return blob.startswith('pentair') or 'intellicenter' in blob or 'pentair' in blob


def ipv4_from_service(item: Mapping[str, Any]) -> str | None:
    """Prefer a usable IPv4 from ``addresses``, then ``host`` if it is not .local."""
    for address in _ipv4_list(item.get('addresses')):
        return address
    referer = item.get('referer')
    if isinstance(referer, Mapping):
        for address in _ipv4_list(referer.get('address') or referer.get('addr')):
            return address
    host = str(item.get('host') or '').strip().rstrip('.')
    if _is_usable_ipv4(host):
        return host
    return None


def units_from_bonjour_payload(payload: Any) -> list[dict]:
    """Return IntelliCenter matches with an IPv4 host."""
    found: list[dict] = []
    seen: set[str] = set()
    for item in unwrap_services(payload):
        if not is_intellicenter_service(item):
            continue
        host = ipv4_from_service(item)
        if not host or host in seen:
            continue
        seen.add(host)
        found.append({
            'name': str(item.get('name') or item.get('fqdn') or host),
            'host': host,
            'port': _port(item.get('port')),
        })
    return found


def host_from_bonjour_payload(payload: Any) -> str | None:
    """First IntelliCenter IPv4 in a BONJOUR reply, or None."""
    units = units_from_bonjour_payload(payload)
    if not units:
        return None
    return units[0]['host']


def _ipv4_list(raw: Any) -> list[str]:
    found: list[str] = []
    if isinstance(raw, (list, tuple)):
        entries = raw
    elif raw:
        entries = [raw]
    else:
        entries = []
    for entry in entries:
        if isinstance(entry, (list, tuple)):
            entry = entry[0] if entry else ''
        if isinstance(entry, Mapping):
            entry = entry.get('address') or entry.get('addr') or ''
        text = str(entry or '').strip()
        if _is_usable_ipv4(text) and text not in found:
            found.append(text)
    return found


def _is_usable_ipv4(text: str) -> bool:
    parts = text.split('.')
    if len(parts) != 4:
        return False
    try:
        quads = [int(part) for part in parts]
    except ValueError:
        return False
    if any(quad < 0 or quad > 255 for quad in quads):
        return False
    if quads[0] in (0, 127) or text.startswith('169.254.'):
        return False
    return True


def _port(value: Any) -> int:
    try:
        if value is None or value == '':
            return 0
        return int(value)
    except (TypeError, ValueError):
        return 0
