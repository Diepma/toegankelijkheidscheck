"""Security (F-03): a scan fetches only http(s) to public addresses; a refusal makes no connection and no lookup."""

import ipaddress
import socket

import pytest

from app.scan import urlguard
from app.scan.urlguard import Refused, check

REFUSED = [
    ("http://127.0.0.1/", "not_public"),
    ("http://127.1/", "not_public"),
    ("http://localhost/", "not_public"),
    ("http://LOCALHOST./", "not_public"),
    ("http://app.localhost/", "not_public"),
    ("http://[::1]/", "not_public"),
    ("http://[::]/", "not_public"),
    ("http://0.0.0.0/", "not_public"),
    ("http://0/", "not_public"),
    ("http://169.254.169.254/latest/meta-data/", "not_public"),
    ("http://[fe80::1]/", "not_public"),
    ("http://10.0.0.1/", "not_public"),
    ("http://172.16.5.4/", "not_public"),
    ("http://192.168.1.1/", "not_public"),
    ("http://100.64.0.1/", "not_public"),
    ("http://[fc00::1]/", "not_public"),
    ("http://224.0.0.1/", "not_public"),
    ("http://240.0.0.1/", "not_public"),
    ("http://255.255.255.255/", "not_public"),
    ("http://2130706433/", "not_public"),
    ("http://0x7f000001/", "not_public"),
    ("http://0177.0.0.1/", "not_public"),
    ("http://0x7f.0.0.1/", "not_public"),
    ("http://017700000001/", "not_public"),
    ("http://[::ffff:127.0.0.1]/", "not_public"),
    ("http://[::ffff:7f00:1]/", "not_public"),
    ("http://[::ffff:169.254.169.254]/", "not_public"),
    ("http://[2002:7f00:1::]/", "not_public"),
    ("http://[64:ff9b::a9fe:a9fe]/", "not_public"),
    ("http://[2001:0:4136:e378:8000:63bf:80ff:fffe]/", "not_public"),
    ("http://db/", "not_public"),
    ("http://backend:8000/api/health", "not_public"),
    ("file:///etc/passwd", "scheme"),
    ("gopher://example.org/", "scheme"),
    ("ftp://example.org/", "scheme"),
    ("javascript:alert(1)", "scheme"),
    ("data:text/html,<p>x</p>", "scheme"),
    ("ws://example.org/", "scheme"),
    ("example.org", "scheme"),
    ("http://user:secret@example.org/", "credentials"),
    ("http://user@example.org/", "credentials"),
    ("http:///nohost", "invalid"),
    ("http://exa mple.org/", "invalid"),
    ("http://example.org:99999/", "invalid"),
    ("http://999.1.1.1/", "invalid"),
    ("http://example.org/" + "a" * 2048, "too_long"),
]


@pytest.fixture
def no_network(monkeypatch):
    """Any lookup or connection fails the test."""

    def forbidden(*args, **kwargs):
        raise AssertionError(f"network used: {args!r}")

    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    return forbidden


@pytest.mark.parametrize(("url", "reason"), REFUSED)
def test_a_forbidden_url_is_refused_without_any_lookup_or_connection(url, reason, no_network):
    with pytest.raises(Refused) as refused:
        check(url, resolve=no_network)
    assert refused.value.reason == reason


@pytest.mark.parametrize(
    "addresses",
    [["127.0.0.1"], ["10.1.2.3"], ["169.254.169.254"], ["93.184.215.14", "192.168.0.10"], ["::1"], ["fd00::5"]],
)
def test_a_name_that_resolves_to_an_internal_address_is_refused(addresses):
    with pytest.raises(Refused) as refused:
        check("https://intern.example.org/", resolve=lambda host, port: addresses)
    assert refused.value.reason == "not_public"


def test_a_name_that_does_not_resolve_is_refused():
    with pytest.raises(Refused) as refused:
        check("https://does-not-exist.example.org/", resolve=lambda host, port: [])
    assert refused.value.reason == "unresolvable"


def test_a_resolver_answer_that_is_no_address_is_refused():
    with pytest.raises(Refused) as refused:
        check("https://odd.example.org/", resolve=lambda host, port: ["not-an-ip"])
    assert refused.value.reason == "unresolvable"


def test_a_public_address_is_allowed_with_the_addresses_to_pin():
    seen = []

    def resolve(host, port):
        seen.append((host, port))
        return ["93.184.215.14", "2606:2800:21f:cb07:6820:80da:af6b:8b2c"]

    allowed = check("https://Example.org/page?q=1", resolve=resolve)
    assert seen == [("example.org", 443)]
    assert allowed.host == "example.org"
    assert allowed.port == 443
    assert allowed.scheme == "https"
    assert allowed.addresses == ("93.184.215.14", "2606:2800:21f:cb07:6820:80da:af6b:8b2c")


def test_a_public_literal_address_needs_no_lookup(no_network):
    allowed = check("http://93.184.215.14:8080/", resolve=no_network)
    assert allowed.addresses == ("93.184.215.14",)
    assert allowed.port == 8080


def test_an_international_domain_name_is_looked_up_in_its_ascii_form():
    allowed = check("https://bücher.example/", resolve=lambda host, port: ["93.184.215.14"] if host.isascii() else [])
    assert allowed.host == "xn--bcher-kva.example"


def test_an_unencodable_host_is_invalid():
    with pytest.raises(Refused) as refused:
        check("https://" + "a" * 70 + ".example/", resolve=lambda host, port: ["93.184.215.14"])
    assert refused.value.reason == "invalid"


def test_the_rule_for_addresses_can_be_replaced_for_the_tests_own_server():
    allowed = check(
        "http://127.0.0.1:8123/page.html",
        address_allowed=lambda address, port: address == ipaddress.ip_address("127.0.0.1") and port == 8123,
    )
    assert allowed.addresses == ("127.0.0.1",)
    with pytest.raises(Refused):
        check("http://127.0.0.1:8124/", address_allowed=lambda address, port: port == 8123)


def test_every_refusal_reads_in_dutch_and_in_english():
    for reason, texts in urlguard.MESSAGES.items():
        refused = Refused(reason)
        assert refused.message("nl") == texts["nl"]
        assert refused.message("en") == texts["en"]
        assert refused.message() == texts["nl"]
        assert texts["nl"] != texts["en"]
    assert "openbare websites" in Refused("not_public").message("nl")
    assert "public websites" in Refused("not_public").message("en")


def test_the_system_resolver_answers_the_addresses_or_nothing(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda host, port, type: [(2, 1, 6, "", ("93.184.215.14", port)), (2, 1, 6, "", ("93.184.215.14", port))],
    )
    assert urlguard.system_resolver("example.org", 443) == ["93.184.215.14"]

    def fails(*args, **kwargs):
        raise socket.gaierror("no such name")

    monkeypatch.setattr(socket, "getaddrinfo", fails)
    assert urlguard.system_resolver("nope.example", 443) == []


def test_embedded_ipv4_is_found_in_every_ipv6_form():
    v6 = ipaddress.IPv6Address
    assert urlguard.embedded_ipv4(v6("::ffff:10.0.0.1")) == ipaddress.IPv4Address("10.0.0.1")
    assert urlguard.embedded_ipv4(v6("2002:0a00:0001::")) == ipaddress.IPv4Address("10.0.0.1")
    assert urlguard.embedded_ipv4(v6("64:ff9b::0a00:0001")) == ipaddress.IPv4Address("10.0.0.1")
    assert urlguard.embedded_ipv4(v6("2606:2800:21f:cb07:6820:80da:af6b:8b2c")) is None
    assert urlguard.embedded_ipv4(ipaddress.IPv4Address("10.0.0.1")) is None
