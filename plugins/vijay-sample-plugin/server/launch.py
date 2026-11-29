"""Prepare per-install dependencies before starting an MCP stdio server."""

import fcntl
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = {
    "hello-mcp": "hello_mcp.py",
    "repo_status": "repo_status.py",
    "git_diff": "index.mjs",
}


def run(*args):
    # MCP reserves stdout for JSON-RPC, including during dependency setup.
    subprocess.run(args, cwd=ROOT, check=True, stdout=sys.stderr)


def prepare(server_name):
    if server_name == "git_diff":
        manifest = ROOT / "package-lock.json"
        marker = ROOT / "node_modules" / ".mcp-dependencies"
        fingerprint = hashlib.sha256(manifest.read_bytes()).hexdigest()
        if not marker.exists() or marker.read_text() != fingerprint:
            run("npm", "ci", "--no-audit", "--no-fund",
                "--cache", str(ROOT / ".npm-cache"))
            marker.write_text(fingerprint)
        return ["node", str(ROOT / "server" / SCRIPTS[server_name])]

    python = ROOT / ".venv" / "bin" / "python"
    marker = ROOT / ".venv" / ".mcp-dependencies"
    fingerprint = hashlib.sha256((ROOT / "requirements.txt").read_bytes()).hexdigest()
    if not python.exists():
        run(sys.executable, "-m", "venv", str(ROOT / ".venv"))
    if not marker.exists() or marker.read_text() != fingerprint:
        run(str(python), "-m", "pip", "install", "--disable-pip-version-check",
            "-r", str(ROOT / "requirements.txt"))
        marker.write_text(fingerprint)
    return [str(python), str(ROOT / "server" / SCRIPTS[server_name])]


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in SCRIPTS:
        raise SystemExit("Usage: launch.py {hello-mcp|repo_status|git_diff}")
    if sys.version_info < (3, 10):
        for name in ("python3.11", "python3.12", "python3.13", "python3.10"):
            python = shutil.which(name)
            if python:
                os.execv(python, [python, str(Path(__file__).resolve()), sys.argv[1]])
        raise SystemExit("Vijay Sample Plugin requires Python 3.10 or newer.")
    # The two Python servers can start together; only one may create the venv.
    with (ROOT / ".mcp-setup.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        command = prepare(sys.argv[1])
    os.chdir(ROOT)
    os.execvp(command[0], command)


if __name__ == "__main__":
    main()
