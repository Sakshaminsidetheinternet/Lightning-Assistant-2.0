import subprocess
import os
from dataclasses import dataclass
from typing import Optional

BLOCKED_PATTERNS = [
    "rm -rf /",        # deletes everything on the system
    "rm -rf /*",       # same thing with wildcard
    "mkfs",            # formats a drive — wipes all data
    "dd if=/dev/zero", # overwrites a drive with zeros
    ":(){ :|:& };:",   # fork bomb — crashes the system by spawning infinite processes
    "chmod -R 777 /",  # makes every file on system world-writable
]

CONFIRM_PATTERNS = [
    "rm -rf",          # deletes folders recursively
    "drop database",   # destroys a database
    "truncate",        # empties a table
    "wipefs",          # wipes filesystem signatures
]

@dataclass
class ExecutionResult:
    stdout: str           # normal output from the command
    stderr: str           # error output from the command
    returncode: int       # 0 = success, anything else = failure
    timed_out: bool       # True if command ran too long
    blocked: bool         # True if command was in the blocklist
    block_reason: Optional[str] = None  # why it was blocked

    @property
    def success(self) -> bool:
        """True only if everything went well."""
        return (
            self.returncode == 0
            and not self.blocked
            and not self.timed_out
        )

    @property
    def output(self) -> str:
        """
        Returns the most useful output.
        On success → stdout. On failure → stderr.
        """
        if self.stdout and self.stderr:
            return self.stdout + "\n[stderr]: " + self.stderr
        return self.stdout or self.stderr or "(no output)"


# ── SafeExecutor ───────────────────────────────────────────────────────────

class SafeExecutor:

    def __init__(self, timeout: int = 30, dry_run: bool = False):
        # How many seconds before we force-kill a command
        self.timeout = timeout

        # If True, we describe what WOULD run but don't actually run it
        # Great for demos and testing
        self.dry_run = dry_run

    def is_blocked(self, command: str) -> tuple:
        """
        Check if command matches any blocked pattern.
        Returns (True, reason) if blocked, (False, None) if safe.
        """
        # Lowercase so we catch "RM -RF /" and "rm -rf /" equally
        cmd_lower = command.lower().strip()

        for pattern in BLOCKED_PATTERNS:
            if pattern in cmd_lower:
                return True, f"Blocked dangerous pattern: '{pattern}'"

        return False, None

    def needs_confirmation(self, command: str) -> bool:
        """
        Returns True if this command should ask the user before running.
        Not fully dangerous but destructive enough to double-check.
        """
        cmd_lower = command.lower()
        return any(pattern in cmd_lower for pattern in CONFIRM_PATTERNS)

    def run(self, command: str) -> ExecutionResult:
        """
        The main method — runs a command safely.
        Steps: check blocklist → dry run check → execute → return result
        """

        # ── Step 1: Check the blocklist first ──
        blocked, reason = self.is_blocked(command)
        if blocked:
            return ExecutionResult(
                stdout="",
                stderr=reason,
                returncode=1,
                timed_out=False,
                blocked=True,
                block_reason=reason,
            )

        # ── Step 2: Dry run — describe but don't execute ──
        if self.dry_run:
            return ExecutionResult(
                stdout=f"[DRY RUN] Would execute: {command}",
                stderr="",
                returncode=0,
                timed_out=False,
                blocked=False,
            )

        # ── Step 3: Actually run the command ──
        try:
            result = subprocess.run(
                command,
                shell=True,       # lets us run full shell commands like "df -h"
                capture_output=True,  # captures stdout and stderr separately
                text=True,        # returns strings instead of raw bytes
                timeout=self.timeout,
                cwd=os.getcwd(),  # run from current directory
                env={
                    **os.environ,
                    # Prevents apt from asking interactive questions
                    "DEBIAN_FRONTEND": "noninteractive"
                },
            )

            return ExecutionResult(
                stdout=result.stdout.strip(),
                stderr=result.stderr.strip(),
                returncode=result.returncode,
                timed_out=False,
                blocked=False,
            )

        # ── Step 4: Handle timeout ──
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                stdout="",
                stderr=f"Command timed out after {self.timeout} seconds",
                returncode=124,
                timed_out=True,
                blocked=False,
            )

        # ── Step 5: Handle any unexpected errors ──
        except Exception as e:
            return ExecutionResult(
                stdout="",
                stderr=str(e),
                returncode=1,
                timed_out=False,
                blocked=False,
            )