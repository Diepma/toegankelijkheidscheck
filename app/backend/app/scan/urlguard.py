"""The trust line (F-03): which URLs a scan may fetch. Only http(s) to public internet addresses.

`check(url)` answers an `Allowed` (the URL, its host, port and the addresses it was checked against, so the
connection can be pinned to them) or raises `Refused` with a reason a person can read, in Dutch and English. A
refusal for a literal address, a numeric host or a forbidden name happens before any DNS lookup or connection.
"""

import ipaddress
import re
import socket
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from urllib.parse import urlsplit

MAX_URL_LENGTH = 2048
SCHEMES = {"http": 80, "https": 443}
# NAT64 (RFC 6052) carries an IPv4 address in its last 32 bits.
_NAT64 = ipaddress.ip_network("64:ff9b::/96")
# A host made only of IPv4 parts in decimal, octal (0…) or hex (0x…): 2130706433, 0177.1, 0x7f.0.0.1.
_NUMERIC_HOST = re.compile(r"^(0x[0-9a-f]+|[0-9]+)(\.(0x[0-9a-f]+|[0-9]+)){0,3}\.?$", re.IGNORECASE)

IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address
Resolver = Callable[[str, int], Iterable[str]]

MESSAGES: dict[str, dict[str, str]] = {
    "too_long": {
        "nl": f"Dit adres is te lang (meer dan {MAX_URL_LENGTH} tekens).",
        "en": f"This address is too long (more than {MAX_URL_LENGTH} characters).",
    },
    "invalid": {
        "nl": "Dit is geen geldig webadres.",
        "en": "This is not a valid web address.",
    },
    "scheme": {
        "nl": "Alleen adressen die beginnen met http:// of https:// kunnen gescand worden.",
        "en": "Only addresses that start with http:// or https:// can be scanned.",
    },
    "credentials": {
        "nl": "Een adres met een gebruikersnaam of wachtwoord erin wordt niet gescand.",
        "en": "An address with a user name or password in it is not scanned.",
    },
    "unresolvable": {
        "nl": "Deze website is niet gevonden. Controleer het adres.",
        "en": "This website could not be found. Check the address.",
    },
    "not_public": {
        "nl": "Dit adres hoort bij een intern of privé-netwerk. Alleen openbare websites kunnen gescand worden.",
        "en": "This address belongs to an internal or private network. Only public websites can be scanned.",
    },
}


class Refused(ValueError):
    """The URL may not be fetched; `reason` is a key of MESSAGES."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason

    def message(self, lang: str = "nl") -> str:
        return MESSAGES[self.reason]["en" if lang == "en" else "nl"]


@dataclass(frozen=True)
class Allowed:
    url: str
    scheme: str
    host: str
    port: int
    addresses: tuple[str, ...]


def system_resolver(host: str, port: int) -> list[str]:
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (socket.gaierror, UnicodeError):
        return []
    return sorted({str(info[4][0]) for info in infos})


def embedded_ipv4(address: IPAddress) -> ipaddress.IPv4Address | None:
    """The IPv4 address an IPv6 address carries (mapped, 6to4, Teredo, NAT64), if any."""
    if not isinstance(address, ipaddress.IPv6Address):
        return None
    if address.ipv4_mapped:
        return address.ipv4_mapped
    if address.sixtofour:
        return address.sixtofour
    if address.teredo:
        return address.teredo[1]
    if address in _NAT64:
        return ipaddress.IPv4Address(int(address) & 0xFFFFFFFF)
    return None


def is_public(address: IPAddress) -> bool:
    inner = embedded_ipv4(address)
    if inner is not None and not is_public(inner):
        return False
    return address.is_global and not (address.is_multicast or address.is_reserved or address.is_unspecified)


def _numeric_ipv4(host: str) -> ipaddress.IPv4Address | None:
    """How a browser reads a numeric host (inet_aton rules), without any lookup."""
    if not _NUMERIC_HOST.match(host):
        return None
    try:
        return ipaddress.IPv4Address(socket.inet_aton(host.rstrip(".")))
    except OSError:
        raise Refused("invalid", host) from None


def _literal(host: str) -> IPAddress | None:
    try:
        return ipaddress.ip_address(host.split("%", 1)[0])
    except ValueError:
        return _numeric_ipv4(host)


def check(
    url: str,
    resolve: Resolver = system_resolver,
    address_allowed: Callable[[IPAddress, int], bool] | None = None,
) -> Allowed:
    """Allow `url` only if it is http(s) to a public address; `address_allowed` replaces the public rule (tests)."""
    allowed_address = address_allowed or (lambda address, _port: is_public(address))
    if len(url) > MAX_URL_LENGTH:
        raise Refused("too_long")
    if any(ord(char) < 0x21 for char in url):
        raise Refused("invalid", "control character or space")
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as error:
        raise Refused("invalid", str(error)) from None
    scheme = parts.scheme.lower()
    if scheme not in SCHEMES:
        raise Refused("scheme", scheme)
    if parts.username is not None or parts.password is not None:
        raise Refused("credentials")
    host = (parts.hostname or "").rstrip(".")
    if not host:
        raise Refused("invalid", "no host")
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        raise Refused("invalid", "host") from None
    port = port or SCHEMES[scheme]

    literal = _literal(host)
    if literal is not None:
        addresses = [literal]
    else:
        if host == "localhost" or host.endswith(".localhost") or "." not in host:
            raise Refused("not_public", host)
        addresses = []
        for found in resolve(host, port):
            try:
                addresses.append(ipaddress.ip_address(found.split("%", 1)[0]))
            except ValueError:
                raise Refused("unresolvable", found) from None
        if not addresses:
            raise Refused("unresolvable", host)
    for address in addresses:
        if not allowed_address(address, port):
            raise Refused("not_public", str(address))
    return Allowed(url=url, scheme=scheme, host=host, port=port, addresses=tuple(str(a) for a in addresses))
