#!/usr/bin/env python3
"""Conductor - lean orchestrator for ARSENAL/phantomhunt.

Order of phases, cheapest/most informative first, tuned for 4GB RAM / i3:

  Phase 0: passive recon        (subdomains via crt.sh, WAF fingerprint
                                  from headers already received) - near 0 RAM
  Phase 1: nuclei                (real Go binary, known-CVE coverage)
  Phase 2: active modules        (IDOR, SSRF, mass assignment, cache
                                  deception, JS secrets mining, hidden
                                  param discovery) - bounded to
                                  effective_concurrency (auto-dropped to
                                  1 if a WAF/CDN was detected in Phase 0)
  Phase 3: report                (reuses PhantomHunt's own Reporter)

Nuclei install (optional, skipped gracefully if absent):
    go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
"""
import argparse
import asyncio
import shutil
import sys

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if __file__.endswith('conductor.py') else os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from rich.console import Console
from rich.prompt import Confirm, Prompt

from core.stealth_engine import StealthEngine
from core.reporter import Reporter
from modules.secrets_miner import SecretsMiner
from modules.param_discovery import ParamDiscovery
from passive_recon import crtsh_subdomains, fingerprint_waf

console = Console()

PRO_LICENSE_MSG = """🔒 [PRO FEATURE] Unlock full OOB, Subdomain Takeover, ChronoLeak Pro & NEXUS Suite.
📩 Contact vendor to get your PRO License: contact@arsenalsec.anonaddy.com"""

def check_pro_lock(feature: str) -> None:
    """Check if PRO feature is unlocked. If not, print message and exit."""
    print(PRO_LICENSE_MSG)
    sys.exit(0)

# Tuned for 4GB RAM / i3: 2 active network modules running at once max.
MAX_CONCURRENT = 2

BANNER = r"""
            ;::::;
          ;::::; :;
        ;:::::'   :;
       ;:::::;     ;.
      ,:::::'       ;           OOO\
      ::::::;       ;          OOOOO\
      ;:::::;       ;         OOOOOOOO
     ,;::::::;     ;'         / OOOOOOO
   ;:::::::::`. ,,,;.        /  / DOOOOOO
 .';:::::::::::::::::;,     /  /     DOOOO
,::::::;::::::;;;;::::;,   /  /        DOOO
;`::::::`'::::::;;;::::: ,#/  /          DOOO
:`:::::::`;::::::;;::: ;::#  /            DOO
::`:::::::`;:::::::: ;::::# /              DO
`:`:::::::`;:::::: ;::::::#/               DO
 :::`:::::::`;; ;:::::::::##                O
 ::::`:::::::`;::::::::;:::#                O
 `:::::`::::::::::::;'`:;::#
  `:::::`::::::::;' /  / `:#
   ::::::`:::::;'  /  /   `#
       [ PHANTOMHUNT V4 - FREE DEMO ]
"""


async def run_nuclei(target: str) -> str:
    """Phase 1: run the real nuclei binary if installed. Skips cleanly if not."""
    if not shutil.which("nuclei"):
        return ("nuclei not installed - skipped. Install: "
                "go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest")
    proc = await asyncio.create_subprocess_exec(
        "nuclei", "-u", target, "-silent",
        "-t", "cves/2020",  # Faster: only 2020 CVEs, fewer templates
        "-c", "3",
        "-bulk-size", "3",
        "-rl", "20",
        "-severity", "high,critical",
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=35.0)
        out = stdout.decode(errors="ignore").strip()
        return out if out else "nuclei ran, no findings"
    except asyncio.TimeoutError:
        proc.kill()
        return "nuclei timed out (slow network or many templates)"


async def main_async() -> None:
    parser = argparse.ArgumentParser(
        prog="conductor", description="Lean orchestrator for PhantomHunt modules"
    )
    parser.add_argument("--target", help="Base target URL, e.g. https://target.com")
    parser.add_argument("--domain", help="Root domain for subdomain enum, e.g. target.com")
    parser.add_argument("--idor-template", help="URL template with {id} for IDOR test")
    parser.add_argument("--id-a", default="1")
    parser.add_argument("--id-b", default="2")
    parser.add_argument("--token-a")
    parser.add_argument("--token-b")
    parser.add_argument("--ssrf-url")
    parser.add_argument("--ssrf-param", default="url")
    parser.add_argument("--mass-url", help="URL for mass assignment POST test")
    parser.add_argument("--cache-url", help="Private URL for cache deception test")
    parser.add_argument("--js-scan", action="store_true",
                         help="Scan target's own JS files for leaked API keys/secrets")
    parser.add_argument("--param-discover", action="store_true",
                         help="Try common hidden query parameters against target")
    parser.add_argument("--takeover", action="store_true",
                         help="Scan subdomains for takeover vulnerabilities")
    parser.add_argument("--oob", action="store_true",
                         help="Generate OOB domain for manual callback testing")
    parser.add_argument("--oob-auto", action="store_true",
                         help="Auto-inject OOB domain into SSRF payloads")
    parser.add_argument("--subdomains", nargs="+",
                         help="List of subdomains to scan for takeover (can use with --takeover)")
    args = parser.parse_args()

    # PRO locks (Free Demo)
    for _feat, _active in [
        ("IDOR Automator", bool(args.idor_template)),
        ("SSRF Scanner", bool(args.ssrf_url)),
        ("Mass Assignment", bool(args.mass_url)),
        ("Cache Deception", bool(args.cache_url)),
        ("Subdomain Takeover", bool(args.takeover)),
        ("OOB Integration", bool(args.oob or args.oob_auto)),
        ("Custom Subdomains", bool(args.subdomains)),
    ]:
        if _active:
            check_pro_lock(_feat)

    console.print(f"[bold cyan]{BANNER}[/bold cyan]")
    console.print("[bold red]LEGAL WARNING: Only use on authorized targets.[/bold red]")
    if not Confirm.ask("Do you have authorization to test this target?"):
        sys.exit(1)

    target = args.target or Prompt.ask("Target URL")
    all_findings: dict = {}

    # ---- Phase 0: passive recon ----
    console.print("\n[bold magenta]Phase 0 - Passive recon[/bold magenta]")
    if args.domain:
        subs = await crtsh_subdomains(args.domain)
        console.print(f"Subdomains found via crt.sh: {len(subs)}")
        all_findings["subdomains"] = {"value": subs[:50], "is_vulnerable": False}
    else:
        console.print("No --domain given, skipping subdomain enum.")

    # Auto-stealth: starts at MAX_CONCURRENT, gets dropped to 1 if a
    # WAF/CDN is detected - fewer simultaneous requests = a much weaker
    # fingerprint for the WAF to flag, at the cost of a slower Phase 2.
    effective_concurrency = MAX_CONCURRENT
    engine = StealthEngine(stealth_mode=True, target=target)
    try:
        probe = await engine.get(target)
        waf = fingerprint_waf(probe.get("headers", {}))
        console.print(f"WAF/CDN fingerprint: {waf}")
        all_findings["waf"] = {"value": waf, "is_vulnerable": False}
        if waf != "none_detected":
            effective_concurrency = 1
            console.print(
                f"[yellow]WAF/CDN detected ({waf}) - auto-stealth: "
                f"dropping Phase 2 concurrency to 1[/yellow]"
            )
    finally:
        await engine.close()

    # ---- Phase 1: nuclei (known-CVE coverage) ----
    console.print("\n[bold magenta]Phase 1 - Nuclei (known vulnerability templates)[/bold magenta]")
    if shutil.which("nuclei"):
        nuclei_out = await run_nuclei(target)
        console.print(nuclei_out[:2000])
        nuclei_hit = bool(nuclei_out) and "no findings" not in nuclei_out and "not installed" not in nuclei_out
    else:
        nuclei_out = "nuclei not installed - skipped. Install: go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest"
        console.print(f"[dim]{nuclei_out}[/dim]")
        nuclei_hit = False
    all_findings["nuclei"] = {"value": nuclei_out, "is_vulnerable": nuclei_hit}

    # ---- Phase 2: bounded-concurrency active modules ----
    console.print(f"\n[bold magenta]Phase 2 - Active modules (max {effective_concurrency} at once)[/bold magenta]")
    sem = asyncio.Semaphore(effective_concurrency)

    async def run_bounded(name: str, coro) -> None:
        async with sem:
            try:
                result = await coro
            except Exception as exc:
                all_findings[name] = {"error": f"{type(exc).__name__}: {exc}", "is_vulnerable": False}
                console.print(f"  [red]error:[/red] {name} -> {type(exc).__name__}: {exc}")
                return
            all_findings[name] = result
            vuln = result.get("is_vulnerable", result.get("is_idor", "n/a"))
            console.print(f"  [green]done:[/green] {name} -> vulnerable={vuln}")

    tasks = []

    def _spawn(name, fn):
        eng = StealthEngine(stealth_mode=True, target=target)
        async def _runner(_eng=eng):
            try:
                return await fn(_eng)
            finally:
                await _eng.close()
        tasks.append(run_bounded(name, _runner()))

    if args.js_scan:
        _spawn("SecretsMining", lambda e: SecretsMiner(e).scan(target))

    if args.param_discover:
        _spawn("ParamDiscovery", lambda e: ParamDiscovery(e).scan(target))

    if tasks:
        await asyncio.gather(*tasks)
    else:
        console.print("  No active Free Demo module flags given (--js-scan / --param-discover) - skipped.")

    # ---- Phase 3: report ----
    reporter = Reporter(target)
    path = reporter.generate_report(all_findings)
    console.print(f"\n[bold cyan]Report saved:[/bold cyan] {path}")


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
