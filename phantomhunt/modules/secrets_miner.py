"""JS secrets miner for Conductor.

Fetches a page, pulls out every <script src="..."> URL, fetches each
JS file through the same stealth engine, and regex-scans for common
leaked secret patterns. No headless browser, no extra RAM cost beyond
one more GET per script found.
"""
import re
import sys
from urllib.parse import urlsplit

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if __file__.endswith('conductor.py') else os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.stealth_engine import StealthEngine

SCRIPT_SRC_RE = re.compile(r'<script[^>]+src=["\']([^"\']+)["\']', re.IGNORECASE)

# Known public vendor/library JS patterns to ignore
# Matches common CDN and vendor file names
VENDOR_PATTERNS = re.compile(
    r"(swagger-ui|swagger\.js|swaggerapi|jquery|bootstrap|react\.development|react\.production|vue\.runtime|angular|vendor\.js|fonts\.googleapis\.com)",
    re.IGNORECASE,
)

SECRET_PATTERNS = {
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "google_api_key": re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    "generic_api_key": re.compile(
        r'(?i)(api[_-]?key|secret[_-]?key)\s*[:=]\s*["\']([0-9a-zA-Z_\-]{16,})["\']\s*[,;}]?'
    ),
    "slack_webhook": re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9/]+"),
    "jwt_like": re.compile(r"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+"),
    "private_key_block": re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----"),
    "azure_storage_key": re.compile(r"DefaultEndpointsProtocol=https;AccountName=[a-zA-Z0-9]{3,};AccountKey=[a-zA-Z0-9+/]{40,}"),
    "patreon_patreon_api": re.compile(r"patreon\.com/api[^'\"]*['\"]?([a-zA-Z0-9]{32})['\"]", re.IGNORECASE),
    "mapbox_token": re.compile(r"pk\.eyJ[a-zA-Z0-9\-_]{40,}"),
    "foursquare_key": re.compile(r"fsq[0-9a-fA-F]{32}"),
    "stripe_secret": re.compile(r"sk_live_[0-9a-zA-Z]{24,}|sk_test_[0-9a-zA-Z]{24,}"),
    "stripe_publishable": re.compile(r"pk_live_[0-9a-zA-Z]{24,}|pk_test_[0-9a-zA-Z]{24,}"),
    "twilio_api_key": re.compile(r"SK[0-9a-zA-Z]{32}"),
    "square_secret": re.compile(r"pk_(live|test)_[0-9a-zA-Z]{16,}"),
    "sendgrid_api_key": re.compile(r"SG\.[0-9a-zA-Z\-_]{22}\.[0-9a-zA-Z\-_]{43}"),
    "mailgun_api_key": re.compile(r"key-[0-9a-zA-Z]{32}"),
}


def _is_vendor_js(url: str) -> bool:
    """Check if URL points to known public vendor/library JS."""
    if VENDOR_PATTERNS.search(url):
        return True
    # Also check for common CDN patterns
    path = urlsplit(url).path.lower()
    if any(cdn in url.lower() for cdn in ['cdn.', 'cdnjs', 'unpkg.com', 'jsdelivr.net', 'flystatic']):
        return True
    return False


def _resolve_url(base_url: str, src: str) -> str:
    """Turn a script src (absolute, protocol-relative, root-relative, or
    relative) into a full URL we can actually fetch."""
    if src.startswith("http://") or src.startswith("https://"):
        return src
    if src.startswith("//"):
        return "https:" + src
    if src.startswith("/"):
        parts = urlsplit(base_url)
        return f"{parts.scheme}://{parts.netloc}{src}"
    if "/" in base_url:
        return base_url.rsplit("/", 1)[0] + "/" + src
    return base_url + "/" + src


class SecretsMiner:
    """Scans a page's own JS files for leaked keys/secrets."""

    def __init__(self, engine: StealthEngine, max_scripts: int = 10):
        self.engine = engine
        self.max_scripts = max_scripts

    async def scan(self, page_url: str) -> dict:
        page_resp = await self.engine.get(page_url, jitter=False)
        html = page_resp.get("text", "") or ""

        script_srcs = SCRIPT_SRC_RE.findall(html)[: self.max_scripts]
        hits = []

        for src in script_srcs:
            js_url = _resolve_url(page_url, src)
            
            # Skip known vendor/library JS files to avoid false positives
            if _is_vendor_js(js_url):
                continue
            
            try:
                js_resp = await self.engine.get(js_url, jitter=False)
            except Exception:
                continue
            js_text = js_resp.get("text", "") or ""
            
            # Skip if it's likely a vendor file by content patterns
            if js_text and _is_vendor_js(js_text[:500]):
                continue
            
            for name, pattern in SECRET_PATTERNS.items():
                match = pattern.search(js_text)
                if match:
                    hits.append({
                        "type": name,
                        "script_url": js_url,
                        "snippet": match.group(0)[:60],
                    })

        return {
            "scripts_scanned": len(script_srcs),
            "hits": hits,
            "is_vulnerable": bool(hits),
        }
