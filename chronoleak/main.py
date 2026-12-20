import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt

from chronoleak.engine import ChronoEngine
from chronoleak.stats import StatsEngine

console = Console()

PRO_LICENSE_MSG = """🔒 [PRO FEATURE] Unlock full OOB, Subdomain Takeover, ChronoLeak Pro & NEXUS Suite.
📩 Contact vendor to get your PRO License: contact@arsenalsec.anonaddy.com"""

def check_pro_lock(feature: str) -> None:
    """Check if PRO feature is unlocked. If not, print message and exit."""
    print(PRO_LICENSE_MSG)
    sys.exit(0)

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
       [ CHRONOLEAK V2 - FREE DEMO ]
"""

async def main_async():
    parser = argparse.ArgumentParser(description="ChronoLeak V2 - Automated Timing Side-Channel")
    parser.add_argument("--target", help="Target URL (use {id} for placement)")
    parser.add_argument("--id-a", default="1", help="Baseline ID (Valid)")
    parser.add_argument("--id-b", default="9999999", help="Target ID (Invalid/Probe)")
    parser.add_argument("--samples", type=int, default=40, help="Number of samples")
    args = parser.parse_args()

    console.print(f"[bold cyan]{BANNER}[/bold cyan]")
    
    # L'Gate dyal l'Autorisation
    console.print("[bold red]⚠️ LEGAL WARNING: Only use on authorized targets.[/bold red]")
    if not Confirm.ask("[bold yellow]Do you have authorization to test this target?[/bold yellow]"):
        console.print("[bold red]Aborting.[/bold red]")
        sys.exit(1)

    # Target
    target_template = args.target or Prompt.ask("[bold cyan]Target URL (use {id} for placement, e.g. https://site.com/api/{id})[/bold cyan]")
    
    if "{id}" not in target_template:
        console.print("[bold red]Error: Target URL must contain {id} placeholder.[/bold red]")
        sys.exit(1)

    id_a = args.id_a
    id_b = args.id_b
    args.samples = min(args.samples, 5)

    url_a = target_template.replace("{id}", id_a)
    url_b = target_template.replace("{id}", id_b)

    # PRO lock for high sample counts (ChronoLeak Pro)
    if args.samples > 5:
        print(PRO_LICENSE_MSG)
        sys.exit(0)

    console.print(f"\n[bold yellow]Testing:[/bold yellow] {url_a} [bold yellow]vs[/bold yellow] {url_b}")
    console.print(f"[bold yellow]Measuring {args.samples} interleaved samples...[/bold yellow]")

    engine = ChronoEngine()
    stats_engine = StatsEngine()

    try:
        results = await engine.interleaved_ab_test(url_a, url_b, samples=args.samples)
        analysis = stats_engine.analyze(results)

        console.print("\n")
        console.print(Panel.fit(
            f"[bold]Baseline (ID {id_a}):[/bold] {analysis.get('median_a_ms', 'N/A')} ms\n"
            f"[bold]Target (ID {id_b}):[/bold] {analysis.get('median_b_ms', 'N/A')} ms\n"
            f"[bold]Delta:[/bold] {analysis.get('delta_ms', 'N/A')} ms\n"
            f"[bold]P-Value:[/bold] {analysis.get('p_value', 'N/A')}\n"
            f"[bold]Timing Leak Detected:[/bold] {'[bold green]YES[/bold green]' if analysis.get('is_significant') else '[bold red]NO[/bold red]'}",
            title="ChronoLeak Oracle Result",
            border_style="green" if analysis.get('is_significant') else "red"
        ))

        out_dir = os.path.expanduser("~/Bureau/Swarm_Reports/chronoleak")
        os.makedirs(out_dir, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = os.path.join(out_dir, f"chronoleak_{ts}.json")
        with open(out_path, "w") as f:
            json.dump({"url_a": url_a, "url_b": url_b, "analysis": analysis}, f, indent=2)
        console.print(f"[dim]Report saved: {out_path}[/dim]")
    finally:
        await engine.close()

if __name__ == "__main__":
    asyncio.run(main_async())
