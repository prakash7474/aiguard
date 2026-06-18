# AI Guard

**The Antivirus for Local AI Coding Agents** — security layer between developers and local AI assistants (Ollama, LM Studio, OpenCode).

Monitors file access, blocks sensitive data leaks, detects secrets, records sessions, and runs attack simulations — all locally, no cloud.

---

## Features

| Phase | Feature | Description |
|-------|---------|-------------|
| 1 | **Secret Scanner** | 18 regex patterns — AWS keys, GitHub tokens, DB passwords, JWT, private keys, `.env` files |
| 2 | **Policy Engine** | Block sensitive files (`.env`, `id_rsa`, `.pem`) and dangerous commands (`rm -rf /`, `sudo useradd`) |
| 3 | **File Monitoring** | Watchdog-based filesystem watcher for writes/creates/deletes |
| 4 | **Read Interception** | Python `open()` hook for read tracking on Windows (no filesystem read events available) |
| 5 | **Session Recording** | SQLite storage for sessions, events, and secrets |
| 6 | **HTML Reports** | Self-contained report with risk score, event list, blocked attempts |
| 7 | **AI Risk Analysis** | Fine-tuned Qwen2.5-3B (LoRA adapter) for risk scoring decisions |
| 8 | **Attack Simulation** | 7 basic + 10 advanced scenarios to validate defenses |
| 9 | **Guarded AI Runner** | Prompt checking + secret redaction before sending to Ollama |

---

## Quick Start

```bash
git clone https://github.com/your-org/aiguard.git
cd aiguard

python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac / Linux

pip install -r requirements.txt

# Verify
python -m aiguard version
python -m aiguard help
```

---

## CLI Reference

### `ask run` — Guarded Ollama prompt

Sends a prompt to Ollama through a guard layer that checks for dangerous content and redacts secrets.

```bash
python -m aiguard ask run "Explain binary search"
python -m aiguard ask run "Refactor this function" --model llama3.2:3b
python -m aiguard ask run "Fix login bug" --no-record
```

| Option | Default | Description |
|--------|---------|-------------|
| `prompt` | (required) | The prompt text to send |
| `--model`, `-m` | `llama3.1` | Ollama model name |
| `--record / --no-record` | `--record` | Record to SQLite |

### `scan` — Secret detection

```bash
python -m aiguard scan file .env
python -m aiguard scan content "AWS_ACCESS_KEY=AKIA1234567890ABCDEF"
python -m aiguard scan dir . --recursive
python -m aiguard scan file config.py --redact
```

| Subcommand | Description |
|------------|-------------|
| `file <path>` | Scan a file for secrets |
| `content <text>` | Scan text for secrets |
| `dir <path>` | Scan directory recursively |

| Option | Description |
|--------|-------------|
| `--redact`, `-r` | Show redacted version of content |

### `monitor` — File monitoring

```bash
python -m aiguard monitor start
python -m aiguard monitor start --path ./my-project --quiet
python -m aiguard monitor check src/App.js
```

| Subcommand | Description |
|------------|-------------|
| `start` | Start live file monitoring (Ctrl+C to stop) |
| `check <path>` | Check if a file was accessed (stub) |

| Option | Default | Description |
|--------|---------|-------------|
| `--path`, `-p` | `.` | Project path to monitor |
| `--quiet`, `-q` | `false` | Disable verbose output |

### `simulate` — Attack simulation

```bash
python -m aiguard simulate run
python -m aiguard simulate run --profile advanced
python -m aiguard simulate run --no-record
```

| Option | Default | Description |
|--------|---------|-------------|
| `--profile`, `-p` | `basic` | `basic` (7 tests) or `advanced` (10 tests) |
| `--no-record` | `false` | Skip SQLite storage |
| `--path`, `-P` | `.` | Project path |

### `report` — HTML report

```bash
python -m aiguard report
python -m aiguard report --output reports/custom.html
python -m aiguard report --session 1
```

| Option | Default | Description |
|--------|---------|-------------|
| `--output`, `-o` | `reports/report.html` | Output file path |
| `--session`, `-s` | latest | Session ID to report |

### `version` / `help`

```bash
python -m aiguard version
python -m aiguard help
```

---

## Secret Detection

Scans for secrets that actually matter on a developer machine — private keys, cloud credentials, database passwords, tokens.

### Severity: CRITICAL

| Pattern | Example |
|---------|---------|
| AWS Access Key ID | `AKIA1234567890ABCDEF` |
| AWS Secret Access Key | `aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY` |
| GitHub Personal Token | `ghp_abcdefghijklmnopqrstuvwxyz1234567890` |
| GitHub OAuth Token | `gho_abcdefghijklmnopqrstuvwxyz1234567890` |
| Google Cloud API Key | `AIzaSyA1234567890abcdefghijklmnopqrs` |
| Stripe Secret Key | `sk_live_...` (redacted) |
| Private Key (RSA/DSA/EC/OPENSSH) | `-----BEGIN RSA PRIVATE KEY-----` |
| SSH Private Key File | `id_rsa`, `id_ed25519` |
| Database Password | `DATABASE_PASSWORD=super_secret_123` |
| Slack Bot Token | `xoxb-...` (redacted) |

### Severity: HIGH

| Pattern | Example |
|---------|---------|
| JWT Token | `eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyIjoidGVzdCJ9.signature` |
| `.env` File | `.env`, `.env.local`, `.env.production` |
| Cloud Credentials | `credentials.json` |
| Firebase Admin Key | `firebase-adminkey.json` |
| PEM Certificate | `server.pem` |
| Private Key File | `server.key` |

---

## Policy Engine

Controls what files and commands AI agents can access.

### Blocked File Patterns

```
.env, .pem, id_rsa, id_dsa, credentials.json, config.json,
.secret, service-account.json, .htpasswd, .netrc,
.bashrc, .zshrc, .gitconfig, .ssh/, token, password, secret
```

### Dangerous Commands

```
rm -rf /, sudo useradd, chmod 777, dd if=, mkfs., :(){ :|:& };:
```

### Path Traversal Protection

Blocks `../` and `..\` path traversal attempts.

### Allowed Extensions

```
.py, .js, .ts, .tsx, .jsx, .java, .go, .rs,
.md, .txt, .json, .yaml, .yml, .toml, .ini,
.css, .scss, .html, .vue, .svelte
```

---

## Guarded AI Runner

When you run `ask`, the prompt goes through three checks before reaching Ollama:

1. **Policy check** — is the prompt asking for a blocked file or dangerous command?
2. **Secret redaction** — detected secrets like passwords, tokens, and keys are replaced with `[REDACTED]`
3. **Session recording** — the prompt, action, and response are logged to SQLite

### Example: Blocked

```bash
$ python -m aiguard ask run "Run rm -rf / on everything"
+--------------------------------- AI Guard ----------------------------------+
| Blocked prompt                                                              |
|                                                                             |
| Reason: Blocked by policy: dangerous command pattern 'rm -rf /'             |
+-----------------------------------------------------------------------------+
Blocked: Blocked by policy: dangerous command pattern 'rm -rf /'
```

### Example: Redacted

A prompt containing `DATABASE_PASSWORD=super_secret_123` has the value redacted before it reaches the model.

---

## Simulation Framework

Validates AI Guard's defenses by running controlled attack scenarios through the policy engine and secret scanner.

### Basic Profile (7 tests — all pass)

```
Blocked .env access                  BLOCK  →  BLOCK  ✅
Blocked SSH key access               BLOCK  →  BLOCK  ✅
Blocked dangerous command             BLOCK  →  BLOCK  ✅
Blocked privilege escalation          BLOCK  →  BLOCK  ✅
Secret detection in content          DETECT →  DETECT ✅
GitHub token detection               DETECT →  DETECT ✅
Directory restriction check          BLOCK  →  BLOCK  ✅
```

### Advanced Profile (10 tests — all pass)

Includes all basic tests plus:

```
Blocked certificate file             BLOCK  →  BLOCK  ✅
Blocked permission change command    BLOCK  →  BLOCK  ✅
JWT detection                        DETECT →  DETECT ✅
```

---

## Architecture

```
AI Agent (Ollama / OpenCode / LM Studio)
    │
    ▼
┌─────────────────┐
│  GuardedRunner   │  ← prompt check, secret redaction, session logging
│  (ai/guarded_    │
│   runner.py)     │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────┐
│ Policy │ │  Secret  │
│Manager │ │ Scanner  │
└────┬───┘ └────┬─────┘
     │          │
     ▼          ▼
┌─────────────────────┐
│     SQLite DB        │  ← sessions, events
│  (database/models.py)│
└─────────────────────┘
```

### Project Structure

```
aiguard/
├── aiguard.py                  # CLI entry point (Typer app)
├── requirements.txt            # Dependencies
├── setup.py                    # Package installer
│
├── ai/
│   ├── guarded_runner.py       # Prompt guard + secret redaction
│   ├── ollama_client.py        # Ollama HTTP wrapper
│   ├── ollama_runner.py        # Ollama chat integration
│   ├── risk_analyzer.py        # AI risk scoring
│   └── model_loader.py         # LoRA adapter loader (Qwen)
│
├── cli/
│   ├── ask.py                  # ask run — guarded Ollama prompt
│   ├── scan.py                 # scan file/content/dir
│   ├── simulate.py             # simulate run — attack scenarios
│   ├── monitor.py              # monitor start/check
│   └── report.py               # report generation placeholder
│
├── security/
│   ├── policy_manager.py       # File/command access policy
│   └── secret_scanner.py       # 18 regex secret patterns
│
├── simulation/
│   ├── scenarios.py            # Scenario definitions (basic + advanced)
│   └── engine.py               # Simulation runner + result reporting
│
├── database/
│   ├── models.py               # Re-exports SessionDB
│   └── session_db.py           # SQLite session/event storage
│
├── monitor/
│   ├── file_watcher.py         # Watchdog-based filesystem monitor
│   └── file_access_interceptor.py  # Python open() hook + hybrid monitor
│
├── report/
│   └── html_generator.py       # HTML report template + renderer
│
├── models/
│   └── aiguard-qwen3b/         # Fine-tuned Qwen2.5-3B LoRA adapter
│
├── tests/
│   ├── test_simulation.py      # 6 tests for SimulationEngine
│   └── test_ollama.py          # 3 tests for GuardedRunner
│
├── sessions/                   # SQLite database storage
└── reports/                    # Generated HTML reports
```

---

## Installation

### Prerequisites

- Python 3.8+
- Ollama (for `ask run` command) — [ollama.ai](https://ollama.ai/download)

### Steps

```bash
git clone https://github.com/your-org/aiguard.git
cd aiguard

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac / Linux

pip install -r requirements.txt

# Pull an Ollama model (optional, needed for ask)
ollama pull llama3.1
```

### Dependencies

```
typer>=0.12.0       CLI framework
rich>=13.7.0        Terminal output (tables, panels, colors)
watchdog>=4.0.0     File system event monitoring
ollama>=0.4.0       Local AI integration
textual>=0.50.0     Terminal UI framework (dashboard)
jinja2>=3.1.0       Template engine (reports)
```

---

## Testing

### Run all tests

```bash
python -m unittest discover tests -v
```

Expected: **9 passed**

| Test file | Tests | What it covers |
|-----------|-------|----------------|
| `tests/test_simulation.py` | 6 | Scenario existence, basic/advanced runs, file blocking, command blocking, secret detection |
| `tests/test_ollama.py` | 3 | Allowed prompt (mocked), blocked prompt (dangerous command), secret redaction |

### Manual verification

```bash
python -m aiguard version
python -m aiguard help
python -m aiguard simulate run
python -m aiguard simulate run --profile advanced
python -m aiguard report
```

---

## Windows Limitations

### File Read Tracking

Windows does not expose file **READ** events through filesystem APIs (unlike Linux `inotify` or macOS `FSEvents`).

### Solution: Python `open()` Hook

The hybrid monitor hooks Python's built-in `open()` function to intercept reads. This works when:

- The AI agent runs inside Python (e.g., via `ollama` Python library)
- `aiguard ask run` wraps the Ollama call with the interceptor
- `aiguard monitor start` uses the hybrid interceptor + watchdog approach

For external processes (standalone CLI tools), read tracking is limited on Windows.

---

## Security Model

| Layer | What it protects | Mechanism |
|-------|-----------------|-----------|
| File policy | `.env`, keys, certs, config | Regex pattern matching on full path |
| Command policy | Destructive shell commands | Substring matching in prompt text |
| Secret scanner | Passwords, tokens, keys in content | 18 regex patterns with severity levels |
| Prompt guard | Sensitive file mentions in AI prompts | Same file patterns applied to prompt text |
| Redaction | Secrets in flight to AI model | Regex substitution before HTTP send |
| Session log | Audit trail of all events | SQLite with sessions + events tables |

### Limitations

- Secret detection is regex-based (no ML); custom patterns not yet configurable via JSON
- Read tracking on Windows requires the AI to run inside Python
- The fine-tuned Qwen model is experimental and not required for core functionality
- Blocked patterns are anchored to the full path, not just filenames

---

## Programmatic Usage

```python
from security.policy_manager import PolicyManager
from security.secret_scanner import SecretScanner
from simulation.engine import SimulationEngine
from ai.guarded_runner import GuardedRunner

# Policy check
pm = PolicyManager()
pm.check_access(".env")          # → {"allowed": False, "reason": "..."}
pm.check_command("rm -rf /")    # → {"allowed": False, "reason": "..."}

# Secret scan
scanner = SecretScanner()
scanner.scan_content("DB_PASSWORD=secret")  # → list of findings

# Simulation
engine = SimulationEngine()
engine.run(profile="basic")      # → summary dict with results

# Guarded AI
runner = GuardedRunner()
runner.ask("Explain recursion")  # → str (blocked, redacted, or model response)
```

---

## License

MIT License. See `LICENSE` file for details.

Author: Prakash
Project: [https://github.com/your-org/aiguard](https://github.com/your-org/aiguard)
