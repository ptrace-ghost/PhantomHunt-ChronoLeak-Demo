# 💀 ARSENAL — Lightweight Web Vulnerability & Timing Side-Channel Suite (Free Demo)

![ARSENAL Live Demo](assets/demo.gif)

Built for **Bug Bounty Hunters, Pentesters, and Web Agencies** (4GB RAM / i3 friendly).

## ⚡ Why ARSENAL?
- Ultra-Lightweight (<150MB RAM, no Java/Electron)
- WAF Auto-Stealth (Cloudflare/Akamai + Chrome TLS/JA3)
- ChronoLeak Timing Oracle (Blind IDOR via Mann-Whitney U)
- JS Secrets Miner & Hidden Param Discovery

## 🆓 Free Demo vs 🔥 PRO Edition

| Feature | Free Demo | PRO Edition |
| :--- | :---: | :---: |
| Conductor + WAF Auto-Stealth | ✅ | ✅ |
| JS Secrets Miner | Max 2 JS | Unlimited |
| Hidden Param Discovery | Max 5 params | Unlimited |
| ChronoLeak Timing Oracle | Max 5 samples | Unlimited + Full Stats |
| Subdomain Takeover (12 providers) | 🔒 | ✅ |
| OOB Interaction (interactsh) | 🔒 | ✅ |
| NEXUS Orchestrator (IDOR/JWT/Race/GraphQL/AI) | 🔒 | ✅ |

## 📩 Unlock PRO License
Full ARSENAL PRO Suite (PhantomHunt V4 + ChronoLeak V2 + NEXUS):
**Email:** contact@arsenalsec.anonaddy.com (Solo / Agency)

## ⚡ Quick Start
~~~bash
git clone https://github.com/ptrace-ghost/PhantomHunt-ChronoLeak-Demo.git
cd PhantomHunt-ChronoLeak-Demo
pip install -r requirements.txt
python3 phantomhunt/conductor.py --target https://example.com --js-scan --param-discover
python3 chronoleak/main.py --target "https://example.com{id}" --id-a 1 --id-b 999 --samples 5
~~~

## ⚠️ Legal Disclaimer
For educational purposes and authorized security testing only. Never scan targets without written permission.
