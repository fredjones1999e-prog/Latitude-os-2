"""Shared, dependency-free policy helpers for Latitude OS 2 applications."""
from __future__ import annotations

import ipaddress
import os
import re
from pathlib import Path


def parse_authorized_private_network(value: str, max_addresses: int = 256) -> ipaddress.IPv4Network:
    """Validate a bounded private IPv4 network for local defensive scans."""
    try:
        network = ipaddress.ip_network(value.strip(), strict=False)
    except ValueError as exc:
        raise ValueError("Enter a valid IPv4 CIDR network.") from exc
    if not isinstance(network, ipaddress.IPv4Network):
        raise ValueError("Only private IPv4 networks are supported.")
    if not network.is_private:
        raise ValueError("Only private IPv4 networks are allowed.")
    if network.num_addresses > max_addresses:
        raise ValueError(f"The target is too large. Limit: {max_addresses} addresses.")
    return network


def validate_network_host(value: str) -> str:
    """Accept a simple DNS hostname or IP literal, never a URL/command string."""
    host = value.strip()
    if not host or not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", host) or host.startswith("-") or ".." in host:
        raise ValueError("Enter a valid hostname or IPv4 address.")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if host.startswith(".") or host.endswith(".") or any(not part or len(part) > 63 for part in host.split(".")):
            raise ValueError("Enter a valid hostname or IPv4 address.")
    return host


def ensure_backup_destination_is_external(destination: str, sources: list[str]) -> Path:
    """Reject a backup destination inside any source tree to prevent recursion."""
    target = Path(os.path.realpath(os.path.abspath(os.path.expanduser(destination))))
    for source in sources:
        source_path = Path(os.path.realpath(os.path.abspath(os.path.expanduser(source))))
        try:
            if os.path.commonpath([str(target), str(source_path)]) == str(source_path):
                raise ValueError("Choose a destination outside the folders being backed up.")
        except ValueError as exc:
            if str(exc).startswith("Choose a destination"):
                raise
            # Different filesystem roots cannot contain one another.
            continue
    return target
