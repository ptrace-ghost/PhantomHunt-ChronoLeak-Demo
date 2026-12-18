![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&&logoColor=white)
![RAM](https://img.shields.io/badge/RAM-%3C150MB%20(4GB%20Friendly)-brightgreen)
![Focus](https://img.shields.io/badge/AppSec-WAF%20Stealth%20%26%20Timing%20Oracle-red)

# 💀 ARSENAL — Lightweight Web Vulnerability & Timing Side-Channel Suite

![ARSENAL Live Demo](assets/demo.gif)


Built for **Bug Bounty Hunters, Pentesters, and Web Agencies** running on real-world hardware (runs smoothly on **4GB RAM / i3**).

### ⚡ Why ARSENAL?
- **Ultra-Lightweight:** Zero heavy Java/Electron bloat. Runs under 150MB RAM.
- **WAF Auto-Stealth:** Automatically fingerprints Cloudflare/Akamai and throttles concurrency + mimics Chrome TLS/JA3 fingerprints.
- **Business Logic & Timing Oracles:** Goes beyond basic CVEs to catch Blind IDOR via Mann-Whitney U statistical timing (`ChronoLeak`), JS Secrets, Hidden Params, and Subdomain Takeovers.

### 🆓 Free Demo vs 🔥 PRO Edition

| Feature | Free Demo | PRO Edition |
| :--- | :---: | :---: |
| Grim Reaper CLI + WAF Auto-Stealth | ✅ | ✅ |
| JS Secrets Miner & Hidden Param Discovery | Limited (2 JS / 5 Params) | **Unlimited** |
| ChronoLeak Timing Side-Channel Oracle | Limited (5 samples) | **Unlimited + Full Stats** |
| Subdomain Takeover (12 Cloud Providers) | 🔒 | ✅ |
| Live OOB Interaction (`interactsh` SSRF/XSS) | 🔒 | ✅ |
| **NEXUS Orchestrator** (IDOR, JWT, Price Tampering, Coupon Race, GraphQL, AI Triage) | 🔒 | ✅ |

### 📩 Unlock PRO License
Want the full unthrottled **ARSENAL PRO Suite** (PhantomHunt V4 + ChronoLeak V2 + NEXUS Orchestrator)?
Contact the vendor directly with your desired plan (Solo / Agency):
👉 **Email:** `contact@arsenalsec.anonaddy.com`

---

### ⚡ Quick Start (30 Seconds)

```bash
git clone https://github.com/ptrace-ghost/PhantomHunt-ChronoLeak-Demo.git
cd PhantomHunt-ChronoLeak-Demo
pip install -r requirements.txt

# 1. Run PhantomHunt (WAF Auto-Stealth + JS Secrets + Hidden Params)
python3 phantomhunt/conductor.py --target https://example.com --js-scan --param-discover

# 2. Run ChronoLeak (Statistical Timing Side-Channel Oracle)
python3 chronoleak/main.py --target "https://example.com{id}" --id-a 1 --id-b 999 --samples 5
```

### ⚠️ Legal Disclaimer
This software is provided for **educational purposes and authorized security testing only**. Never scan targets without explicit written permission.
