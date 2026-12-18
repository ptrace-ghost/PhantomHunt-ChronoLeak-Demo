import datetime
import os
import re
import json


class Reporter:
    """Generates Markdown reports from scan findings."""

    def __init__(self, target: str, output_dir: str = "~/Bureau/Swarm_Reports/phantomhunt"):
        self.target = target
        self.output_dir = os.path.expanduser(output_dir)

    def generate_report(self, findings: dict) -> str:
        """Build Markdown report from findings dict, save it, return path."""
        date_str = datetime.date.today().isoformat()

        lines = [
            f"# PhantomHunt Report - {self.target}",
            "",
            f"Date: {date_str}",
            "",
        ]

        for module_name, result in findings.items():
            is_vuln = result.get("is_vulnerable") or result.get("is_idor")
            status = "VULNERABLE" if is_vuln else "SECURE"
            lines.append(f"## Module: {module_name}")
            lines.append(f"Status: {status}")
            lines.append(f"Details: {json.dumps(result, default=str)}")
            lines.append("")

        report_content = "\n".join(lines).rstrip("\n") + "\n"

        os.makedirs(self.output_dir, exist_ok=True)
        safe_target = re.sub(r"[^A-Za-z0-9._-]", "_", self.target).lstrip(".-")
        report_path = os.path.join(self.output_dir, f"{safe_target}_phantomhunt.md")

        # Backup existing report before overwrite.
        if os.path.exists(report_path):
            backup_path = report_path + ".bak"
            with open(report_path, "r", encoding="utf-8") as src:
                data = src.read()
            with open(backup_path, "w", encoding="utf-8") as dst:
                dst.write(data)

        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)

        return os.path.abspath(report_path)
