import argparse
import asyncio
import os
import json
import sys

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.columns import Columns

from core.stealth_engine import StealthEngine
from modules.idor_automator import IDORAutomator
from modules.price_tampering import PriceTamperingAgent
from modules.coupon_race import CouponRaceAgent
from modules.ssrf_scanner import SSRFScanner
from modules.jwt_auditor import JWTAuditor
from modules.bypass_403 import Bypass403Agent
from modules.open_redirect import OpenRedirectAgent
from core.reporter import Reporter

console = Console()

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

NOTICE = """
[bold cyan]🕵️‍♂️ Guide Rapide :[/bold cyan]
[bold yellow]🔑 Token :[/bold yellow] F12 -> Network -> Headers -> Copy 'Bearer'
[bold yellow]🚪 IDOR :[/bold yellow] Besoin de 2 comptes (Token A & B)
[bold yellow]🎫 JWT :[/bold yellow] 1 Token suffit
[bold yellow]🍦 Price :[/bold yellow] Besoin d'un Token
[bold yellow]📦 SSRF :[/bold yellow] Besoin d'un Token
[bold yellow]🔀 Redirect :[/bold yellow] Besoin d'un Token
"""

PRO_LICENSE_MSG = """🔒 [PRO FEATURE] Unlock full OOB, Subdomain Takeover, ChronoLeak Pro & NEXUS Suite.
📩 Contact vendor to get your PRO License: contact@arsenalsec.anonaddy.com"""

def check_pro_lock(feature: str) -> None:
    """Check if PRO feature is unlocked. If not, print message and exit."""
    print(PRO_LICENSE_MSG)
    sys.exit(0)

def check_scope_file(path: str) -> bool:
    return os.path.isfile(path)

def ask_bug_bounty() -> bool:
    ans = Prompt.ask("[bold cyan]Are you using a Bug Bounty program? (y/n)[/bold cyan]", choices=["y", "n"], default="n")
    return ans == "y"

def ask_scope_path() -> str:
    path = Prompt.ask("[bold cyan]Scope file path (e.g. scope.txt)[/bold cyan]", default="scope.txt")
    if check_scope_file(path):
        console.print("[bold green][+] Scope file found.[/bold green]")
    else:
        console.print("[bold yellow]⚠️  WARNING: Scope file not found. Proceeding at your own risk.[/bold yellow]")
    return path

def ask_stealth() -> bool:
    ans = Prompt.ask("[bold cyan]Do you want to work in the shadows? (y/n)[/bold cyan]", choices=["y", "n"], default="n")
    return ans == "y"

def print_summary(target: str, scope_ok: bool, bounty: bool, stealth: bool) -> None:
    scope_status = "PASSED" if scope_ok else "FAILED"
    mode = "BUG BOUNTY" if bounty else "NO BOUNTY"
    console.print(Panel.fit(
        f"[bold]Target:[/bold] {target}\n"
        f"[bold]Mode:[/bold] {mode}\n"
        f"[bold]Scope Check:[/bold] [{'green' if scope_ok else 'red'}]{scope_status}[/{'green' if scope_ok else 'red'}]\n"
        f"[bold]Stealth:[/bold] {'[green]ON[/green]' if stealth else '[dim]OFF[/dim]'}",
        title="PhantomHunt Config",
        border_style="cyan"
    ))

async def run_idor_scan(template, id_a, id_b, token_a, token_b, stealth):
    engine = StealthEngine(stealth_mode=stealth)
    automator = IDORAutomator(engine)
    try:
        return await automator.scan(template, id_a, id_b, token_a, token_b)
    finally:
        await engine.close()

async def main_async():
    parser = argparse.ArgumentParser(prog="phantomhunt")
    parser.add_argument("--target", help="Target URL")
    parser.add_argument("--template", help="IDOR template")
    parser.add_argument("--id-a", help="ID A")
    parser.add_argument("--id-b", help="ID B")
    parser.add_argument("--token-a", help="Token A")
    parser.add_argument("--token-b", help="Token B")
    parser.add_argument("--price-scan", help="Price Scan URL")
    parser.add_argument("--payload", help="JSON payload")
    parser.add_argument("--coupon-scan", help="Coupon URL")
    parser.add_argument("--coupon-payload", help="Coupon payload")
    parser.add_argument("--coupon-requests", type=int, default=5)
    parser.add_argument("--ssrf-scan", help="SSRF URL")
    parser.add_argument("--ssrf-param", default="url")
    parser.add_argument("--jwt", help="JWT token")
    parser.add_argument("--bypass-scan", help="403 Bypass URL")
    parser.add_argument("--open-redirect", help="Open Redirect URL")
    parser.add_argument("--redirect-param", default="redirect")
    
    args = parser.parse_args()
    
    console.print(Columns([BANNER, NOTICE]))
    all_findings = {}

    if not any([args.template, args.price_scan, args.coupon_scan, args.ssrf_scan, args.jwt, args.bypass_scan, args.open_redirect]):
        console.print("\n[bold magenta]--- Smart Wizard ---[/bold magenta]")
        if not args.target:
            args.target = Prompt.ask("[bold cyan]Target (URL / domain)[/bold cyan]")
        bounty = ask_bug_bounty()
        scope_ok = False
        if bounty:
            scope_path = ask_scope_path()
            scope_ok = check_scope_file(scope_path)
            target_label = f"{args.target} | scope: {scope_path}"
        else:
            console.print("[bold red]⚠️  WARNING: We are not responsible if you use this tool on unauthorized targets. Proceeding at your own risk.[/bold red]")
            target_label = args.target
        stealth = ask_stealth()
        print_summary(target_label, scope_ok, bounty, stealth)

        if Prompt.ask("[bold cyan]Do you want to test IDOR? (y/n)[/bold cyan]", choices=["y", "n"], default="n") == "y":
            args.template = Prompt.ask("[bold cyan]IDOR URL Template (e.g. https://site.com/api/{id})[/bold cyan]")
            args.id_a = Prompt.ask("[bold cyan]ID A[/bold cyan]")
            args.id_b = Prompt.ask("[bold cyan]ID B[/bold cyan]")
            args.token_a = Prompt.ask("[bold cyan]Token A[/bold cyan]", password=True)
            args.token_b = Prompt.ask("[bold cyan]Token B[/bold cyan]", password=True)
        if Prompt.ask("[bold cyan]Do you want to test JWT? (y/n)[/bold cyan]", choices=["y", "n"], default="n") == "y":
            check_pro_lock("JWT Auditor")
            args.jwt = Prompt.ask("[bold cyan]JWT Token[/bold cyan]", password=True)
        if Prompt.ask("[bold cyan]Do you want to test Price Tampering? (y/n)[/bold cyan]", choices=["y", "n"], default="n") == "y":
            check_pro_lock("Price Tampering")
            args.price_scan = Prompt.ask("[bold cyan]Price Scan URL[/bold cyan]")
            args.payload = Prompt.ask("[bold cyan]JSON Payload (e.g. {\"price\": 100})[/bold cyan]", default='{"item": "test", "price": 100, "quantity": 1}')
            args.token_a = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        if Prompt.ask("[bold cyan]Do you want to test SSRF? (y/n)[/bold cyan]", choices=["y", "n"], default="n") == "y":
            check_pro_lock("SSRF Scanner")
            args.ssrf_scan = Prompt.ask("[bold cyan]SSRF Scan URL[/bold cyan]")
            args.ssrf_param = Prompt.ask("[bold cyan]Param name[/bold cyan]", default="url")
            args.token_a = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        if Prompt.ask("[bold cyan]Do you want to test 403 Bypass? (y/n)[/bold cyan]", choices=["y", "n"], default="n") == "y":
            check_pro_lock("403 Bypass")
            args.bypass_scan = Prompt.ask("[bold cyan]403 Bypass URL (e.g. https://site.com/admin)[/bold cyan]")
            args.token_a = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        if Prompt.ask("[bold cyan]Do you want to test Open Redirect? (y/n)[/bold cyan]", choices=["y", "n"], default="n") == "y":
            check_pro_lock("Open Redirect")
            args.open_redirect = Prompt.ask("[bold cyan]Open Redirect URL[/bold cyan]")
            args.redirect_param = Prompt.ask("[bold cyan]Param name (default redirect)[/bold cyan]", default="redirect")
            args.token_a = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
    else:
        bounty = False
        scope_ok = False
        target_label = args.target
        stealth = False
        console.print("[bold cyan]Automation Mode: Skipping interactive prompts.[/bold cyan]")

    if args.template:
        check_pro_lock("IDOR Automator")
        id_a = args.id_a or Prompt.ask("[bold cyan]ID A (User A)[/bold cyan]")
        id_b = args.id_b or Prompt.ask("[bold cyan]ID B (User B)[/bold cyan]")
        token_a = args.token_a or Prompt.ask("[bold cyan]Token A[/bold cyan]", password=True)
        token_b = args.token_b or Prompt.ask("[bold cyan]Token B[/bold cyan]", password=True)
        result = await run_idor_scan(args.template, id_a, id_b, token_a, token_b, stealth)
        all_findings["IDOR"] = result
        idor_status = "YES" if result.get("is_idor") else "NO"
        console.print(Panel.fit(
            f"[bold]IDOR Detected:[/bold] {idor_status}\n"
            f"[bold]Confidence:[/bold] {result.get('confidence', 'low').upper()}\n"
            f"[bold]Status B:[/bold] {result.get('status_b', 'N/A')}\n"
            f"[bold]Status C:[/bold] {result.get('status_c', 'N/A')}",
            title="IDOR Scan Result",
            border_style="green" if result.get("is_idor") else "yellow"
        ))

    if args.jwt:
        check_pro_lock("JWT Auditor")
        auditor = JWTAuditor()
        result = auditor.analyze(args.jwt)
        all_findings["JWT"] = result
        vuln_status = "YES" if result.get("is_vulnerable") else "NO"
        issues = result.get("issues", [])
        issues_text = "\n".join([f"{i.get('severity')}: {i.get('issue')}" for i in issues]) if issues else "None"
        console.print(Panel.fit(
            f"[bold]Vulnerable:[/bold] {vuln_status}\n"
            f"[bold]Issues:[/bold]\n{issues_text}",
            title="JWT Audit Result",
            border_style="green" if result.get("is_vulnerable") else "yellow"
        ))

    if args.price_scan:
        check_pro_lock("Price Tampering")
        payload_str = args.payload or '{"item": "test", "price": 100, "quantity": 1}'
        try:
            payload_dict = json.loads(payload_str)
        except Exception:
            payload_dict = {"item": "test", "price": 100, "quantity": 1}
        token = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        engine = StealthEngine(stealth_mode=stealth)
        agent = PriceTamperingAgent(engine)
        try:
            result = await agent.scan(args.price_scan, payload_dict, token)
            all_findings["PriceTampering"] = result
            console.print(Panel.fit(
                f"[bold]Original:[/bold] {result.get('original')}\n"
                f"[bold]Price Zero:[/bold] {result.get('price_zero')}\n"
                f"[bold]Quantity Negative:[/bold] {result.get('quantity_negative')}\n"
                f"[bold]Vulnerable:[/bold] {'YES' if result.get('is_vulnerable') else 'NO'}\n"
                f"[bold]Confidence:[/bold] {result.get('confidence', 'low').upper()}",
                title="Price Tampering Scan Result",
                border_style="green" if result.get("is_vulnerable") else "yellow"
            ))
        finally:
            await engine.close()

    if args.coupon_scan:
        check_pro_lock("Coupon Race")
        payload_str = args.coupon_payload or '{"coupon": "DISCOUNT50"}'
        try:
            payload_dict = json.loads(payload_str)
        except Exception:
            payload_dict = {"coupon": "DISCOUNT50"}
        token = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        engine = StealthEngine(stealth_mode=stealth)
        agent = CouponRaceAgent(engine)
        try:
            result = await agent.scan(args.coupon_scan, payload_dict, token, args.coupon_requests)
            all_findings["CouponRace"] = result
            console.print(Panel.fit(
                f"[bold]Total Sent:[/bold] {result.get('total_sent')}\n"
                f"[bold]Success Count:[/bold] {result.get('success_count')}\n"
                f"[bold]Vulnerable:[/bold] {'YES' if result.get('is_vulnerable') else 'NO'}\n"
                f"[bold]Confidence:[/bold] {result.get('confidence', 'low').upper()}",
                title="Coupon Race Scan Result",
                border_style="green" if result.get("is_vulnerable") else "yellow"
            ))
        finally:
            await engine.close()

    if args.ssrf_scan:
        check_pro_lock("SSRF Scanner")
        token = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        engine = StealthEngine(stealth_mode=stealth)
        scanner = SSRFScanner(engine)
        try:
            result = await scanner.scan(args.ssrf_scan, args.ssrf_param, token)
            all_findings["SSRF"] = result
            console.print(Panel.fit(
                f"[bold]Param:[/bold] {result.get('param')}\n"
                f"[bold]Payloads Tested:[/bold] {result.get('payloads_tested')}\n"
                f"[bold]Vulnerable:[/bold] {'YES' if result.get('is_vulnerable') else 'NO'}\n"
                f"[bold]Evidence:[/bold] {result.get('evidence', 'N/A')}",
                title="SSRF Scan Result",
                border_style="green" if result.get("is_vulnerable") else "yellow"
            ))
        finally:
            await engine.close()

    if args.bypass_scan:
        check_pro_lock("403 Bypass")
        token = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        engine = StealthEngine(stealth_mode=stealth)
        agent = Bypass403Agent(engine)
        try:
            result = await agent.scan(args.bypass_scan, token)
            all_findings["Bypass403"] = result
            console.print(Panel.fit(
                f"[bold]URL:[/bold] {result.get('url')}\n"
                f"[bold]Original Status:[/bold] {result.get('original_status')}\n"
                f"[bold]Bypass Status:[/bold] {result.get('bypass_status')}\n"
                f"[bold]Bypass Header:[/bold] {result.get('bypass_header', 'N/A')}\n"
                f"[bold]Vulnerable:[/bold] {'YES' if result.get('is_vulnerable') else 'NO'}",
                title="403 Bypass Scan Result",
                border_style="green" if result.get("is_vulnerable") else "yellow"
            ))
        finally:
            await engine.close()

    if args.open_redirect:
        check_pro_lock("Open Redirect")
        token = args.token_a or Prompt.ask("[bold cyan]Token[/bold cyan]", password=True)
        engine = StealthEngine(stealth_mode=stealth)
        agent = OpenRedirectAgent(engine)
        try:
            result = await agent.scan(args.open_redirect, args.redirect_param, token)
            all_findings["OpenRedirect"] = result
            console.print(Panel.fit(
                f"[bold]Param:[/bold] {result.get('param')}\n"
                f"[bold]Payloads Tested:[/bold] {result.get('payloads_tested')}\n"
                f"[bold]Vulnerable:[/bold] {'YES' if result.get('is_vulnerable') else 'NO'}\n"
                f"[bold]Location Header:[/bold] {result.get('location_header', 'N/A')}",
                title="Open Redirect Scan Result",
                border_style="green" if result.get("is_vulnerable") else "yellow"
            ))
        finally:
            await engine.close()

    if all_findings:
        reporter = Reporter(args.target)
        report_path = reporter.generate_report(all_findings)
        console.print(Panel.fit(
            f"All scans complete. Report saved to: [bold cyan]{report_path}[/bold cyan]",
            title="Report Generated",
            border_style="green"
        ))
    else:
        console.print("\nSetup complete. Provide flags or use Wizard to run scans.")

def main():
    asyncio.run(main_async())

if __name__ == "__main__":
    main()
