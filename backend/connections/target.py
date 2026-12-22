import ipaddress
import socket

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field


class UnsafeHostError(Exception):

    pass


@dataclass(frozen=True, slots=True)
class DatabaseTarget:

    host: str
    port: int
    database: str
    username: str
    password: str = field(repr=False)
    ssl_mode: str = "require"


# A context variable keeps credentials out of the LangGraph state, which can
# be traced or logged. asyncio.to_thread copies the context into its thread.
# None means the built-in demo database.
_current_target: ContextVar[DatabaseTarget | None] = ContextVar(
    "database_target",
    default=None
)


def current_target() -> DatabaseTarget | None:

    return _current_target.get()


@contextmanager
def use_target(target: DatabaseTarget | None) -> Iterator[None]:

    token = _current_target.set(target)

    try:
        yield
    finally:
        _current_target.reset(token)


NAT64_NETWORK = ipaddress.ip_network("64:ff9b::/96")


def is_public_address(address: str) -> bool:

    ip = ipaddress.ip_address(address)

    if ip.version == 6:

        if ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped

        elif ip in NAT64_NETWORK or ip.sixtofour or ip.teredo:
            return False

    return ip.is_global and not ip.is_multicast


def resolve_host(
    host: str,
    port: int,
    allow_private: bool = False
) -> str:
    """Resolve a user-supplied host to the one address we will connect to.

    The caller must connect to the returned address, not the name, so DNS
    cannot change between this check and the connection.
    """

    try:
        results = socket.getaddrinfo(
            host,
            port,
            type=socket.SOCK_STREAM
        )
    except (OSError, UnicodeError) as exc:
        raise UnsafeHostError(
            "Database host could not be found"
        ) from exc

    # Many hosting platforms have no IPv6 route, so prefer IPv4.
    results.sort(key=lambda item: item[0] != socket.AF_INET)

    addresses = [item[4][0] for item in results]

    if not addresses:
        raise UnsafeHostError("Database host could not be found")

    if not allow_private and not all(
        is_public_address(address) for address in addresses
    ):
        raise UnsafeHostError(
            "Database host must be reachable on the public internet"
        )

    return addresses[0]
