"""ChronoLeak timing side-channel engine."""

import asyncio
import time
import httpx


class ChronoEngine:
    """Engine for measuring HTTP response times in nanoseconds."""

    def __init__(self):
        # Khdemna b http2=True bach n9isso l'wa9t f l'network
        self.client = httpx.AsyncClient(http2=True, timeout=10.0)

    async def measure(self, url: str, headers: dict = None) -> dict:
        """Measure response time in nanoseconds."""
        start = time.perf_counter_ns()
        try:
            resp = await self.client.get(url, headers=headers)
            end = time.perf_counter_ns()
            return {
                "url": url,
                "status": resp.status_code,
                "elapsed_ns": end - start
            }
        except Exception as e:
            end = time.perf_counter_ns()
            return {
                "url": url,
                "status": None,
                "error": str(e),
                "elapsed_ns": end - start
            }

    async def interleaved_ab_test(self, baseline_url: str, target_url: str, headers: dict = None, samples: int = 10) -> list:
        """Send A-B-A-B requests to cancel out network jitter."""
        results = []
        for _ in range(samples):
            # A (Baseline)
            res_a = await self.measure(baseline_url, headers)
            results.append(res_a)
            # B (Target)
            res_b = await self.measure(target_url, headers)
            results.append(res_b)
        return results

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
