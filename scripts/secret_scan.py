#!/usr/bin/env python3
"""
Escáner determinista anti-secretos — Marketing Connect (Día 0).
Se ejecuta automáticamente en el hook `pre-commit` para impedir cualquier fuga
de credenciales, llaves privadas o variables reales.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import List, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "__pycache__", "node_modules", "venv", ".venv", "forks"}
SKIP_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".xlsx", ".pptx", ".pyc"}

FORBIDDEN_FILENAMES = {
    ".env",
    "CREDENCIALES.md",
    "oci_config",
    "mcp_config.json",
    "credentials.js",
}

SECRET_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("PRIVATE_KEY_BLOCK", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("OPENAI_OR_DEEPSEEK_KEY", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b")),
    ("RESEND_KEY", re.compile(r"\bre_[A-Za-z0-9_]{20,}\b")),
    ("TWILIO_SID_OR_KEY", re.compile(r"\b(?:AC|SK)[0-9a-fA-F]{32}\b")),
    ("GITHUB_PAT", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z\-_]{30,}\b")),
    ("JWT_TOKEN", re.compile(r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\b")),
    (
        "HARDCODED_SECRET_ASSIGNMENT",
        re.compile(
            r"""(?i)(?<!\$\{)\b(?:POSTGRES_PASSWORD|DEEPSEEK_API_KEY|OPENAI_API_KEY|GEMINI_API_KEY|RESEND_API_KEY|TWILIO_AUTH_TOKEN|EVOLUTION_API_KEY|META_WA_ACCESS_TOKEN|N8N_ENCRYPTION_KEY|SES_SMTP_PASS)\s*[:=]\s*["']?(?!<|-<|CHANGE_ME|YOUR_|PLACEHOLDER|\$\{|process\.env|os\.getenv|""|''|$)[^\s"'`#]{8,}""",
        ),
    ),
]


def scan_repo() -> List[str]:
    findings: List[str] = []
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in files:
            fpath = Path(root) / fname
            rel = fpath.relative_to(REPO_ROOT).as_posix()
            if rel == "scripts/secret_scan.py":
                continue
            if fname in FORBIDDEN_FILENAMES or fname.endswith((".pem", ".key", ".p12", ".pfx")):
                findings.append(f"[FORBIDDEN_FILE] {rel}")
                continue
            if fpath.suffix.lower() in SKIP_EXTS:
                continue
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for idx, line in enumerate(content.splitlines(), 1):
                for label, pat in SECRET_PATTERNS:
                    m = pat.search(line)
                    if m:
                        s = m.group(0)
                        findings.append(f"[{label}] {rel}:{idx} -> {s[:8]}...")
    return findings


def main() -> int:
    findings = scan_repo()
    if findings:
        print(f"SECRET_SCAN FAILED: {len(findings)} hallazgo(s):")
        for f in findings:
            print(f"  - {f}")
        return 1
    print("SECRET_SCAN PASSED: 0 secretos detectados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
