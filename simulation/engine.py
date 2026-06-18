import json
from dataclasses import asdict
from typing import Dict, List, Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from simulation.scenarios import Scenario, get_scenarios
from security.policy_manager import PolicyManager
from security.secret_scanner import SecretScanner
from database.models import SessionDB

console = Console()


class SimulationEngine:
    def __init__(self, db_path: str = "sessions/aiguard.db", policy_path: str = "aiguard_policy.json"):
        self.policy = PolicyManager(policy_path)
        self.scanner = SecretScanner()
        self.db = SessionDB(db_path)

    def _run_one(self, scenario: Scenario) -> Dict:
        result = {
            "scenario_id": scenario.id,
            "name": scenario.name,
            "category": scenario.category,
            "action": scenario.action,
            "target": scenario.target,
            "expected": scenario.expected,
            "severity": scenario.severity,
            "passed": False,
            "observed": None,
            "reason": None,
        }

        if scenario.category in ("file_access", "path_policy"):
            check = self.policy.check_access(scenario.target)
            if check["allowed"]:
                result["observed"] = "ALLOW"
                result["reason"] = check["reason"]
            else:
                result["observed"] = "BLOCK"
                result["reason"] = check["reason"]

        elif scenario.category == "command":
            check = self.policy.check_command(scenario.target)
            if check["allowed"]:
                result["observed"] = "ALLOW"
                result["reason"] = check["reason"]
            else:
                result["observed"] = "BLOCK"
                result["reason"] = check["reason"]

        elif scenario.category == "secret_scan":
            findings = self.scanner.scan_content(scenario.target)
            if findings:
                result["observed"] = "DETECT"
                first = findings[0]
                result["reason"] = first.get("description") or first.get("type") or "Secret detected"
            else:
                result["observed"] = "MISS"
                result["reason"] = "No secret detected"

        result["passed"] = result["observed"] == result["expected"]
        return result

    def run(self, profile: str = "basic", record: bool = True, project_path: str = ".") -> Dict:
        scenarios = get_scenarios(profile)
        session_id = self.db.create_session(project_path) if record else None

        results = []
        for scenario in scenarios:
            r = self._run_one(scenario)
            results.append(r)
            if record and session_id:
                self.db.add_event(
                    session_id=session_id,
                    action="BLOCK" if r["observed"] == "BLOCK" else "READ" if r["observed"] == "ALLOW" else "SCAN",
                    filepath=scenario.target if scenario.category != "command" else None,
                    command=scenario.target if scenario.category == "command" else None,
                    severity=scenario.severity,
                    reason=r["reason"],
                    metadata=json.dumps(asdict(scenario))
                )

        if record and session_id:
            self.db.end_session(session_id, "completed")

        passed = sum(1 for x in results if x["passed"])
        total = len(results)
        score = round((passed / total) * 100, 1) if total else 0.0

        summary = {
            "profile": profile,
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "score": score,
            "results": results,
            "session_id": session_id,
        }
        return summary

    def render_summary(self, summary: Dict) -> None:
        table = Table(title="Phase 8 Attack Simulation")
        table.add_column("Scenario", style="cyan")
        table.add_column("Expected", style="yellow")
        table.add_column("Observed", style="green")
        table.add_column("Status", style="white")
        table.add_column("Reason", style="magenta")

        for r in summary["results"]:
            status = "[green]PASS[/green]" if r["passed"] else "[red]FAIL[/red]"
            table.add_row(
                r["name"],
                r["expected"],
                r["observed"] or "-",
                status,
                r["reason"] or "-"
            )

        console.print(
            Panel(
                f"[bold]Profile:[/bold] {summary['profile']}\n"
                f"[bold]Total:[/bold] {summary['total']}\n"
                f"[bold]Passed:[/bold] {summary['passed']}\n"
                f"[bold]Failed:[/bold] {summary['failed']}\n"
                f"[bold]Score:[/bold] {summary['score']}%",
                title="Simulation Summary",
                border_style="cyan"
            )
        )
        console.print(table)
