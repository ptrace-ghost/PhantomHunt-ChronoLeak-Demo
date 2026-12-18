"""ChronoLeak stats engine for analyzing timing results."""

import statistics
import numpy as np
from scipy.stats import mannwhitneyu


class StatsEngine:
    """Analyzes timing measurements using statistical tests."""

    def analyze(self, results: list) -> dict:
        """Analyze interleaved A-B results to find significant timing differences."""
        # Separate A (Baseline) and B (Target)
        times_a = [r["elapsed_ns"] for r in results[0::2] if r.get("status") is not None]
        times_b = [r["elapsed_ns"] for r in results[1::2] if r.get("status") is not None]

        if not times_a or not times_b:
            return {"error": "No valid measurements"}

        # Convert to milliseconds for readability
        times_a_ms = [t / 1_000_000 for t in times_a]
        times_b_ms = [t / 1_000_000 for t in times_b]

        # Calculate medians
        median_a = statistics.median(times_a_ms)
        median_b = statistics.median(times_b_ms)
        delta = median_b - median_a

        # Mann-Whitney U test (non-parametric statistical test)
        try:
            stat, p_value = mannwhitneyu(times_a_ms, times_b_ms, alternative='two-sided')
        except ValueError:
            # If all values are identical
            p_value = 1.0

        return {
            "median_a_ms": round(median_a, 3),
            "median_b_ms": round(median_b, 3),
            "delta_ms": round(delta, 3),
            "p_value": round(p_value, 5),
            "is_significant": bool(p_value < 0.01)
        }
