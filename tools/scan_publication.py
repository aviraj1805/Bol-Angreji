"""Scan every Git-index file before publication, without printing secret values.

Run alongside a maintained scanner such as Gitleaks. This is a conservative
project-specific path/token check, not proof that no secret can exist.
"""
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def scan():
    raw = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT)
    paths = [p for p in raw.decode().split('\0') if p]
    forbidden_dirs = {'instance', '.venv', 'venv', '__pycache__', '.pytest_cache',
                      'dist', 'build', '.publish', 'credentials', 'secrets', 'node_modules'}
    forbidden_ext = {'.db', '.sqlite', '.sqlite3', '.key', '.pem', '.p12', '.zip', '.docx', '.pdf', '.pyc'}
    rules = {
        'private invite': re.compile(rb'/invite#[A-Za-z0-9_-]{16,}'),
        'private key': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
        'GitHub token': re.compile(rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})'),
        'cloud access key': re.compile(rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
        'embedded URL credential': re.compile(rb'https?://[^\s/<>:]+:[^\s/<>]+@'),
    }
    findings = []
    for name in paths:
        path = PurePosixPath(name)
        if any(part in forbidden_dirs for part in path.parts) or path.suffix.lower() in forbidden_ext or path.name == '.env' or path.name.startswith('.env.'):
            findings.append((name, 'private/generated path'))
        content = subprocess.check_output(['git', 'show', ':' + name], cwd=ROOT)
        for label, pattern in rules.items():
            if pattern.search(content):findings.append((name, label))
    for name, label in findings:print(f'{name}: {label}')
    print(f'Scanned {len(paths)} Git-index files; {len(findings)} findings. No secret values printed.')
    return bool(findings)


if __name__ == '__main__':sys.exit(scan())
