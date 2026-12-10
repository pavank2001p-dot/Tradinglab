"""Caps on sign-in, sign-up and reset requests, so passwords can't be guessed at speed and the site
can't be used to mail strangers in bulk.

Attempts are kept in Postgres (table auth_attempts), so the limits hold across restarts and
several API instances. Each check counts the attempts with the same key in the last window;
keys look like "login-email:ann@example.com" or "signup-ip:203.0.113.7".
"""
import math
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request

from . import config


def client_ip(request: Request) -> str:
    """The visitor's address. The website's proxy sets X-GL-Client-IP from the address Vercel saw
    (see web/src/middleware.ts); calls straight to the API fall back to X-Forwarded-For, then to the
    connection. These headers can be forged by callers that skip the website, which is why the
    per-account limits, keyed by email, don't depend on them."""
    for h in ("x-gl-client-ip", "x-forwarded-for"):
        v = request.headers.get(h, "").split(",")[0].strip()
        if v:
            return v[:64]
    return request.client.host if request.client else "unknown"


def retry_after(c, key: str, limit: int, window: timedelta) -> int | None:
    """Seconds until another attempt with this key is allowed, or None if it is allowed now."""
    if limit <= 0:
        return None
    rows = c.execute(
        "SELECT at FROM auth_attempts WHERE key = %s AND at > now() - %s ORDER BY at DESC LIMIT %s",
        (key, window, limit),
    ).fetchall()
    if len(rows) < limit:
        return None
    oldest = rows[-1]["at"]
    return max(1, math.ceil((oldest + window - datetime.now(timezone.utc)).total_seconds()))


def record(c, *keys: str) -> None:
    for k in keys:
        c.execute("INSERT INTO auth_attempts (key) VALUES (%s)", (k,))
    # Old rows are never needed again; clear them now and then.
    c.execute("DELETE FROM auth_attempts WHERE at < now() - interval '1 day' AND random() < 0.05")


def clear(c, key: str) -> None:
    c.execute("DELETE FROM auth_attempts WHERE key = %s", (key,))


def _wait(seconds: int) -> str:
    m = math.ceil(seconds / 60)
    return "a minute" if m <= 1 else f"{m} minutes"


def too_many(seconds: int, message: str) -> HTTPException:
    return HTTPException(429, message.format(wait=_wait(seconds)), headers={"Retry-After": str(seconds)})


def check(c, checks: list[tuple[str, int, timedelta, str]]) -> None:
    """Raises 429 for the first (key, limit, window, message) whose limit is used up."""
    for key, limit, window, message in checks:
        s = retry_after(c, key, limit, window)
        if s is not None:
            raise too_many(s, message)


def login_window() -> timedelta:
    return timedelta(minutes=config.LOGIN_WINDOW_MINUTES)
