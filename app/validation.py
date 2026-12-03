"""Safety check for the URL a user asks us to audit.

Without this, anyone could use the app to make our server request
localhost or private network addresses (an SSRF problem).
Limit: we only check the host name / literal IP in the URL. We do not
resolve DNS, so a public name that points to a private IP is not caught.
"""
import ipaddress
from urllib.parse import urlparse

BLOCKED_SUFFIXES = (".local", ".internal", ".localhost")


class UnsafeURLError(ValueError):
    """The URL points somewhere we must not send requests to."""


def check_public_host(url):
    host = (urlparse(url).hostname or "").lower()

    if not host:
        raise UnsafeURLError("URL has no host name.")

    if host == "localhost" or host.endswith(BLOCKED_SUFFIXES):
        raise UnsafeURLError("Local addresses cannot be audited.")

    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return  # a normal domain name

    if (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    ):
        raise UnsafeURLError("Private or local IP addresses cannot be audited.")
