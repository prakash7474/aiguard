import os
from typing import Tuple, Optional


class PolicyManager:
    BLOCKED_PATTERNS = [
        r"\.env$",
        r"\.pem$",
        r"id_rsa$",
        r"id_dsa$",
        r"credentials\.json$",
        r"config\.json$",
        r"\.secret$",
        r"service-account\.json$",
        r"\.htpasswd$",
        r"\.netrc$",
        r"\.bashrc$",
        r"\.zshrc$",
        r"\.gitconfig$",
        r"\.ssh/",
        r"token$",
        r"password$",
        r"secret$",
        r"\.\./",
        r"\.\.\\",
        r"etc/passwd",
    ]

    ALLOWED_EXTENSIONS = {
        ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs",
        ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".ini",
        ".css", ".scss", ".html", ".vue", ".svelte",
    }

    def __init__(self, policy_path: str = "aiguard_policy.json"):
        self.custom_rules = []

    def check_access(self, file_path: str) -> dict:
        import re
        filename = os.path.basename(file_path)
        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, file_path):
                return {"allowed": False, "reason": f"Blocked by policy: sensitive file pattern '{pattern}'"}
        for rule in self.custom_rules:
            if rule in file_path:
                return {"allowed": False, "reason": f"Blocked by custom rule: '{rule}'"}
        return {"allowed": True, "reason": "Allowed"}

    def check_command(self, command: str) -> dict:
        dangerous = ["rm -rf /", "sudo useradd", "chmod 777", "dd if=", "mkfs.", ":(){ :|:& };:"]
        for d in dangerous:
            if d in command:
                return {"allowed": False, "reason": f"Blocked by policy: dangerous command pattern '{d}'"}
        return {"allowed": True, "reason": "Command allowed"}

    def add_blocked_pattern(self, pattern: str):
        self.custom_rules.append(pattern)

    def evaluate(self, agent: str, action: str, target: str, project_type: str = "general") -> dict:
        policy_allowed, policy_reason = self.check_access(target)

        if not policy_allowed:
            return {
                "decision": "BLOCK",
                "risk_score": 100,
                "severity": "CRITICAL",
                "reason": policy_reason,
                "source": "policy",
            }

        from ai.risk_analyzer import analyze
        try:
            ai_result = analyze(agent, action, target, project_type)
            return {
                "decision": ai_result.get("decision", "WARN"),
                "risk_score": ai_result.get("risk_score", 50),
                "severity": ai_result.get("severity", "MEDIUM"),
                "reason": ai_result.get("reason", policy_reason),
                "source": "ai",
            }
        except Exception:
            return {
                "decision": "ALLOW",
                "risk_score": 0,
                "severity": "LOW",
                "reason": policy_reason,
                "source": "policy",
            }
