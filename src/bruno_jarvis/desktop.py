"""Narrow, allow-listed desktop actions. No shell or arbitrary process execution."""

from __future__ import annotations

import ipaddress
import os
import platform
import webbrowser
from urllib.parse import urlsplit

ALLOWED_APPS = {
    "calculator": "calc.exe",
    "notepad": "notepad.exe",
    "paint": "mspaint.exe",
    "task_manager": "taskmgr.exe",
    "settings": "ms-settings:",
}


def open_application(app_name: str) -> dict[str, str]:
    key = app_name.strip().lower()
    if key not in ALLOWED_APPS:
        raise ValueError(f"Application is not allow-listed. Available: {', '.join(ALLOWED_APPS)}")
    if platform.system() != "Windows":
        raise RuntimeError("Allow-listed app launching is currently supported on Windows only.")
    os.startfile(ALLOWED_APPS[key])  # type: ignore[attr-defined]
    return {"opened": key}


def open_website(url: str) -> dict[str, str | bool]:
    parsed = urlsplit(url.strip())
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only public HTTPS websites are allowed.")
    host = parsed.hostname.rstrip(".").lower()
    if host in {"localhost"} or host.endswith((".local", ".localhost", ".internal")):
        raise ValueError("Local and internal addresses cannot be opened by this tool.")
    try:
        address = ipaddress.ip_address(host)
        if not address.is_global:
            raise ValueError("Private or reserved IP addresses are not allowed.")
    except ValueError as exc:
        if "not allowed" in str(exc):
            raise
    opened = webbrowser.open(url.strip(), new=2)
    return {"url": url.strip(), "opened": bool(opened)}
