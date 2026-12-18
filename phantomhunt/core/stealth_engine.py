"""PhantomHunt stealth engine — HTTP layer with browser-impersonation mode."""

import asyncio
import random
import time
from typing import Optional
from urllib.parse import urlparse

import httpx
from curl_cffi.requests import AsyncSession


class StealthEngine:
    """Async HTTP client wrapper.

    stealth_mode=True  -> curl_cffi impersonating Chrome 110 (TLS/JA3 fingerprint match).
    stealth_mode=False -> plain httpx.AsyncClient.

    Falls back to plain httpx for localhost/non-TLS targets where curl_cffi
    has known issues with the curl backend.
    """

    # Requests that hang this long are treated as failed (4GB/i3: no idle pile-up).
    DEFAULT_TIMEOUT = 30.0

    def __init__(self, stealth_mode: bool, target: str = None):
        self.stealth_mode = bool(stealth_mode)
        self.target = target
        self._fallback_mode = False

        # curl_cffi has issues with localhost - auto-fallback to httpx
        # For HTTPS targets, curl_cffi should work fine
        if stealth_mode and target:
            parsed = urlparse(target)
            if parsed.hostname in (None, "localhost", "127.0.0.1", "::1"):
                self._fallback_mode = True

        if self._fallback_mode or not self.stealth_mode:
            self._client = httpx.AsyncClient(timeout=self.DEFAULT_TIMEOUT)
        elif self.stealth_mode:
            self._client = AsyncSession(impersonate="chrome110", timeout=self.DEFAULT_TIMEOUT)

    async def close(self) -> None:
        """Release the underlying session."""
        try:
            if hasattr(self._client, 'aclose'):
                await self._client.aclose()
            elif hasattr(self._client, 'close'):
                # curl_cffi's close() is async despite not being named 'aclose'
                result = self._client.close()
                if asyncio.iscoroutine(result):
                    await result
        except Exception:
            pass  # already closed or backend-specific no-op

    async def __aenter__(self) -> "StealthEngine":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.close()

    @staticmethod
    async def _jitter(min_s: float = 0.5, max_s: float = 2.0) -> None:
        """Human-like random pause before each request."""
        await asyncio.sleep(random.uniform(min_s, max_s))

    def _get_kwargs(self, allow_redirects: bool) -> dict:
        """Get keyword args for httpx based on client type."""
        if hasattr(self._client, 'follow_redirects'):  # httpx client
            return {"follow_redirects": allow_redirects}
        return {"allow_redirects": allow_redirects}

    async def get(self, url: str, headers: Optional[dict] = None, jitter: bool = True, allow_redirects: bool = True) -> dict:
        """GET `url` after random jitter.

        Returns dict:
            success: {status_code, text, headers, elapsed_ms}
            failure: {error, status_code: None}
        """
        t0 = time.perf_counter()
        try:
            if jitter:
                await self._jitter()
            resp = await self._client.get(url, headers=headers, **self._get_kwargs(allow_redirects))
            resp_headers = dict(resp.headers) if resp.headers is not None else {}
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            return {
                "status_code": resp.status_code,
                "text": resp.text,
                "headers": resp_headers,
                "elapsed_ms": elapsed_ms,
            }
        except Exception as exc:  # noqa: BLE001 - boundary: return error dict, never raise
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            return {
                "error": f"{type(exc).__name__}: {exc}",
                "status_code": None,
                "elapsed_ms": elapsed_ms,
            }

    async def post(self, url: str, json: dict, headers: Optional[dict] = None, jitter: bool = True, allow_redirects: bool = True) -> dict:
        """POST `json` to `url` after random jitter.

        Returns dict:
            success: {status_code, text, headers, elapsed_ms}
            failure: {error, status_code: None}
        """
        t0 = time.perf_counter()
        try:
            if jitter:
                await self._jitter()
            resp = await self._client.post(url, json=json, headers=headers, **self._get_kwargs(allow_redirects))
            resp_headers = dict(resp.headers) if resp.headers is not None else {}
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            return {
                "status_code": resp.status_code,
                "text": resp.text,
                "headers": resp_headers,
                "elapsed_ms": elapsed_ms,
            }
        except Exception as exc:  # noqa: BLE001 - boundary: return error dict, never raise
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            return {
                "error": f"{type(exc).__name__}: {exc}",
                "status_code": None,
                "elapsed_ms": elapsed_ms,
            }
