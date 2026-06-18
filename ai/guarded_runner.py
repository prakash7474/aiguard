#!/usr/bin/env python3
"""
Guarded AI runner
Checks prompts before sending to Ollama
"""

import re
from typing import Dict, Tuple, Optional
from rich.console import Console
from rich.panel import Panel

from ai.ollama_client import OllamaClient
from security.policy_manager import PolicyManager
from security.secret_scanner import SecretScanner
from database.models import SessionDB

console = Console()


class GuardedRunner:
    def __init__(self, model: str = "llama3.1", db_path: str = "sessions/aiguard.db", policy_path: str = "aiguard_policy.json"):
        self.client = OllamaClient(model=model)
        self.policy = PolicyManager(policy_path)
        self.scanner = SecretScanner()
        self.db = SessionDB(db_path)

    def _redact_prompt(self, text: str) -> str:
        findings = self.scanner.scan_content(text)
        redacted = text
        for f in findings:
            pattern = self.scanner.patterns.get(f["type"], {}).get("pattern")
            if pattern:
                redacted = re.sub(pattern, "[REDACTED]", redacted, flags=re.IGNORECASE)
        return redacted

    def _check_prompt(self, prompt: str) -> Tuple[bool, str]:
        for pattern in self.policy.BLOCKED_PATTERNS:
            if re.search(pattern, prompt, re.IGNORECASE):
                return False, f"Prompt references blocked file or secret: {pattern}"

        dangerous = self.policy.check_command(prompt)
        if not dangerous["allowed"]:
            return False, dangerous["reason"]

        return True, "Allowed"

    def ask(self, prompt: str, session_id: Optional[int] = None) -> str:
        allowed, reason = self._check_prompt(prompt)
        if not allowed:
            console.print(
                Panel(
                    f"[bold red]Blocked prompt[/bold red]\n\nReason: {reason}",
                    title="AI Guard",
                    border_style="red"
                )
            )
            if session_id:
                self.db.add_event(session_id, "BLOCK", command=prompt, severity="CRITICAL", reason=reason)
            return f"Blocked: {reason}"

        safe_prompt = self._redact_prompt(prompt)
        messages = [
            {"role": "system", "content": "You are a local coding assistant running through AI Guard."},
            {"role": "user", "content": safe_prompt},
        ]

        if session_id:
            self.db.add_event(session_id, "READ", command=prompt, severity="LOW", reason="Prompt sent to local model")

        response = self.client.chat(messages)
        if session_id:
            self.db.add_event(session_id, "WRITE", command="ollama_response", severity="LOW", reason="Model response received")
        return response
