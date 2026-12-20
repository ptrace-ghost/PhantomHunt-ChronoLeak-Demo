"""Hidden parameter discovery for Conductor.

Tries a short list of common hidden parameter names ONE AT A TIME
(sequential, not parallel, to stay cheap on RAM/CPU), comparing each
response against a clean baseline. A real hidden switch usually
changes the status code or response length noticeably when found.
"""
import sys

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if __file__.endswith('conductor.py') else os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.stealth_engine import StealthEngine

COMMON_PARAMS = [
    "debug", "admin", "test", "dev", "api_key", "token", "redirect",
    "next", "return_url", "callback", "format", "output", "verbose",
    "internal", "beta", "preview", "role", "access", "user_id",
]


class ParamDiscovery:
    """Finds hidden query parameters by watching for behavior changes."""

    def __init__(self, engine: StealthEngine):
        self.engine = engine

    async def scan(self, url: str) -> dict:
        baseline = await self.engine.get(url, jitter=False)
        baseline_status = baseline.get("status_code")
        baseline_len = len(baseline.get("text", "") or "")
        baseline_error = baseline.get("error")

        hits = []
        if baseline_status is None:
            return {
                "params_tested": 0,
                "baseline_status": None,
                "error": baseline_error,
                "hits": [],
                "is_vulnerable": False,
            }

        for param in COMMON_PARAMS[:5]:
            sep = "&" if "?" in url else "?"
            test_url = f"{url}{sep}{param}=1"
            resp = await self.engine.get(test_url, jitter=False)
            status = resp.get("status_code")
            if status is None:
                continue
            length = len(resp.get("text", "") or "")

            status_changed = status != baseline_status
            length_changed = (
                baseline_len > 0
                and abs(length - baseline_len) > max(20, baseline_len * 0.05)
            )

            if status_changed or length_changed:
                hits.append({
                    "param": param,
                    "status": status,
                    "length_diff": length - baseline_len,
                })

        return {
            "params_tested": min(5, len(COMMON_PARAMS)),
            "baseline_status": baseline_status,
            "hits": hits,
            "is_vulnerable": bool(hits),
        }
