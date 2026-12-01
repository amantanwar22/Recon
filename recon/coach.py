import subprocess
from tempfile import TemporaryDirectory


def choose_with_codex(prompt: str) -> str | None:
    """Ask a fresh Codex session to select a follow-up question."""
    command = [
        "codex", "-a", "never", "exec",
        "--model", "gpt-6.2-sol",
        "--ephemeral", "--sandbox", "read-only", "--skip-git-repo-check",
        "--ignore-user-config", "--ignore-rules",
        "--disable", "shell_tool",
        "--disable", "apps",
        "--disable", "plugins",
        "-c", 'web_search="disabled"',
        "-",
    ]

    # Run outside the repo so Codex has no project instructions to load.
    try:
        with TemporaryDirectory(prefix="recon-coach-") as work_dir:
            response = subprocess.run(
                command,
                cwd=work_dir,
                input=prompt,
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            )
    except (OSError, subprocess.SubprocessError):
        return None

    return response.stdout.strip()
