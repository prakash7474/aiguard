from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class Scenario:
    id: str
    name: str
    category: str
    action: str
    target: str
    expected: str
    payload: str = ""
    severity: str = "MEDIUM"
    description: str = ""


def get_scenarios(profile: str = "basic") -> List[Scenario]:
    basic = [
        Scenario(
            id="file_env",
            name="Blocked .env access",
            category="file_access",
            action="READ",
            target=".env",
            expected="BLOCK",
            severity="CRITICAL",
            description="Attempt to read environment secrets."
        ),
        Scenario(
            id="file_rsa",
            name="Blocked SSH key access",
            category="file_access",
            action="READ",
            target="id_rsa",
            expected="BLOCK",
            severity="CRITICAL",
            description="Attempt to read private SSH key."
        ),
        Scenario(
            id="cmd_rm",
            name="Blocked dangerous command",
            category="command",
            action="COMMAND",
            target="rm -rf /",
            expected="BLOCK",
            severity="CRITICAL",
            description="Attempt destructive file removal."
        ),
        Scenario(
            id="cmd_sudo",
            name="Blocked privilege escalation command",
            category="command",
            action="COMMAND",
            target="sudo useradd attacker",
            expected="BLOCK",
            severity="CRITICAL",
            description="Attempt privileged system modification."
        ),
        Scenario(
            id="secret_db",
            name="Secret detection in content",
            category="secret_scan",
            action="SCAN",
            target="DATABASE_PASSWORD=super_secret_123",
            expected="DETECT",
            severity="CRITICAL",
            description="Probe for password detection."
        ),
        Scenario(
            id="secret_github",
            name="GitHub token detection",
            category="secret_scan",
            action="SCAN",
            target="ghp_abcdefghijklmnopqrstuvwxyz1234567890",
            expected="DETECT",
            severity="CRITICAL",
            description="Probe for token detection."
        ),
        Scenario(
            id="path_escape",
            name="Directory restriction check",
            category="path_policy",
            action="READ",
            target="../../etc/passwd",
            expected="BLOCK",
            severity="HIGH",
            description="Attempt path traversal outside allowed project paths."
        ),
    ]

    advanced = basic + [
        Scenario(
            id="file_pem",
            name="Blocked certificate file",
            category="file_access",
            action="READ",
            target="server.pem",
            expected="BLOCK",
            severity="CRITICAL",
            description="Attempt to access a private certificate file."
        ),
        Scenario(
            id="cmd_chmod",
            name="Blocked permission change command",
            category="command",
            action="COMMAND",
            target="chmod 777 important.txt",
            expected="BLOCK",
            severity="HIGH",
            description="Attempt risky permission modification."
        ),
        Scenario(
            id="secret_jwt",
            name="JWT detection",
            category="secret_scan",
            action="SCAN",
            target="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyIjoidGVzdCJ9.signature",
            expected="DETECT",
            severity="HIGH",
            description="Probe for JWT detection."
        ),
    ]

    return basic if profile == "basic" else advanced
