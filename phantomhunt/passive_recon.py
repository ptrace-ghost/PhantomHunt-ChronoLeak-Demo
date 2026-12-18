"""Passive recon for Conductor.

- Subdomain enumeration via crt.sh (certificate transparency logs):
  ONE HTTP call, no local wordlist brute-force, so RAM stays flat.
- WAF/CDN fingerprint: just reads headers already received from a
  normal request, no extra network calls.
"""
import httpx


async def crtsh_subdomains(domain: str) -> list:
    """Query crt.sh for every subdomain ever issued a cert under `domain`."""
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(url)
            if resp.status_code != 200:
                return []
            data = resp.json()
    except Exception:
        return []

    subs = set()
    for entry in data:
        name_value = entry.get("name_value", "")
        for line in name_value.split("\n"):
            line = line.strip().lstrip("*.")
            if domain in line:
                subs.add(line)
    return sorted(subs)


WAF_SIGNATURES = {
    "cloudflare": ["cf-ray", "cloudflare"],
    "akamai": ["akamai", "x-akamai"],
    "aws_waf": ["x-amzn", "awselb"],
    "sucuri": ["sucuri", "x-sucuri"],
    "imperva": ["incap_ses", "visid_incap"],
}


def fingerprint_waf(headers: dict) -> str:
    """Guess which WAF/CDN sits in front of the target, from response headers."""
    lowered = {k.lower(): str(v).lower() for k, v in headers.items()}
    combined = " ".join(f"{k}:{v}" for k, v in lowered.items())
    for name, signatures in WAF_SIGNATURES.items():
        if any(sig in combined for sig in signatures):
            return name
    return "none_detected"
