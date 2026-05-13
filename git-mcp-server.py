#!/usr/bin/env python3
"""
A basic MCP server for interacting with local git repositories.

Implements the Model Context Protocol (MCP) over stdio using JSON-RPC 2.0.
No external dependencies required — only the Python standard library.

Tools provided:
  git_status   - Show working tree status for a repository
  git_log      - Show commit history
  git_diff     - Show unstaged or staged changes
  git_branch   - List branches
  git_show     - Show a specific commit
  git_blame    - Show who last modified each line of a file
  git_fetch    - Fetch updates from the remote repository
  git_reset    - Reset current branch to a specified state (optionally hard/force)
"""

import json
import subprocess
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = Path("/home/kleber/canonical/kernel").expanduser().resolve()


# ---------------------------------------------------------------------------
# Git helpers
# ---------------------------------------------------------------------------

def repo_path_for_series(series: str) -> Path:
    """Return the repository path for a given Ubuntu series."""
    return BASE_DIR / series / "linux"


def run_git(repo: str, args: list[str], timeout: int = 30) -> tuple[str, str | None]:
    """Run a git command in the given repo directory.

    Returns (stdout, error_message). error_message is None on success.
    """
    path = Path(repo).expanduser().resolve()
    if not path.is_dir():
        return "", f"Repository path does not exist: {repo}"

    try:
        result = subprocess.run(
            ["git", "-C", str(path)] + args,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if result.returncode != 0:
            stderr = result.stderr.strip()
            return "", f"git error (exit {result.returncode}): {stderr}"
        return result.stdout, None
    except FileNotFoundError:
        return "", "git is not installed or not in PATH"
    except subprocess.TimeoutExpired:
        return "", f"git command timed out after {timeout}s"


# ---------------------------------------------------------------------------
# Tool definitions (advertised to the client)
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "git_status",
        "description": (
            "Show the working tree status of a local git repository, "
            "including staged, unstaged, and untracked files."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "short": {
                    "type": "boolean",
                    "description": "Use short format output. Defaults to false.",
                    "default": False,
                },
            },
            "required": ["series"],
        },
    },
    {
        "name": "git_log",
        "description": "Show the commit history of a local git repository.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "max_count": {
                    "type": "integer",
                    "description": "Maximum number of commits to show. Defaults to 20.",
                    "default": 20,
                },
                "branch": {
                    "type": "string",
                    "description": "Branch or ref to show history for. Defaults to HEAD.",
                },
                "author": {
                    "type": "string",
                    "description": "Filter commits by author name or email.",
                },
                "since": {
                    "type": "string",
                    "description": "Show commits more recent than this date (e.g. '2 weeks ago').",
                },
                "oneline": {
                    "type": "boolean",
                    "description": "Use one-line format. Defaults to true.",
                    "default": True,
                },
            },
            "required": ["series"],
        },
    },
    {
        "name": "git_diff",
        "description": (
            "Show changes in a local git repository. "
            "By default shows unstaged changes. Use 'staged' to see staged changes."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "staged": {
                    "type": "boolean",
                    "description": "Show staged (cached) changes instead of unstaged. Defaults to false.",
                    "default": False,
                },
                "commit": {
                    "type": "string",
                    "description": "Show diff against this commit or ref (e.g. 'HEAD~1', 'main').",
                },
                "path": {
                    "type": "string",
                    "description": "Limit diff to this file or directory path.",
                },
            },
            "required": ["series"],
        },
    },
    {
        "name": "git_branch",
        "description": "List branches in a local git repository.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "all": {
                    "type": "boolean",
                    "description": "Include remote-tracking branches. Defaults to false.",
                    "default": False,
                },
                "verbose": {
                    "type": "boolean",
                    "description": "Show branch tip commit and upstream info. Defaults to false.",
                    "default": False,
                },
            },
            "required": ["series"],
        },
    },
    {
        "name": "git_show",
        "description": "Show the details and diff of a specific commit.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "commit": {
                    "type": "string",
                    "description": "Commit hash or ref to show (e.g. 'HEAD', 'abc1234'). Defaults to HEAD.",
                    "default": "HEAD",
                },
                "stat": {
                    "type": "boolean",
                    "description": "Show a diffstat instead of the full patch. Defaults to false.",
                    "default": False,
                },
            },
            "required": ["series"],
        },
    },
{
        "name": "git_blame",
        "description": "Show who last modified each line of a file (git blame).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "file": {
                    "type": "string",
                    "description": "Path to the file, relative to the repository root.",
                },
                "line_start": {
                    "type": "integer",
                    "description": "First line to annotate (1-indexed).",
                },
                "line_end": {
                    "type": "integer",
                    "description": "Last line to annotate (1-indexed).",
                },
            },
            "required": ["series", "file"],
        },
    },
    {
        "name": "git_pull",
        "description": (
            "Fetch from and integrate with another repository or a local branch. "
            "By default runs 'git pull' using the remote tracked branch. "
            "Use 'rebase' to rebase the current branch on top of the upstream branch after fetching."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "rebase": {
                    "type": "boolean",
                    "description": "Use --rebase to rebase the current branch on top of the upstream branch after fetching. Defaults to false.",
                    "default": False,
                },
            },
            "required": ["series"],
        },
    },
    {
        "name": "git_fetch",
        "description": (
            "Fetch updates from a remote repository. "
            "By default fetches from 'origin'. "
            "Use 'prune' to remove remote-tracking references that no longer exist on the remote."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "remote": {
                    "type": "string",
                    "description": "Remote to fetch from. Defaults to 'origin'.",
                    "default": "origin",
                },
                "prune": {
                    "type": "boolean",
                    "description": "Prune remote-tracking branches that no longer exist on the remote. Defaults to false.",
                    "default": False,
                },
            },
            "required": ["series"],
        },
    },
    {
        "name": "git_reset",
        "description": (
            "Reset the current branch to a specified state. "
            "By default performs a soft reset (keeps changes in working tree). "
            "Use 'hard' to discard all changes (--hard). "
            "Use 'commit' to specify a target commit/ref (defaults to HEAD)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "series": {
                    "type": "string",
                    "description": "Ubuntu series name (e.g. 'noble', 'mantic'). The repo is located at /home/kleber/canonical/kernel/<series>/linux/.",
                },
                "commit": {
                    "type": "string",
                    "description": "Target commit or ref to reset to (e.g. 'HEAD~1', 'origin/master-next'). Defaults to HEAD.",
                    "default": "HEAD",
                },
                "hard": {
                    "type": "boolean",
                    "description": "Perform a hard reset (--hard), discarding all changes in the working tree and index. Defaults to false.",
                    "default": False,
                },
            },
            "required": ["series"],
        },
    },
]


# ---------------------------------------------------------------------------
# Tool handlers
# ---------------------------------------------------------------------------

def handle_git_status(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    short = args.get("short", False)
    cmd = ["status"]
    if short:
        cmd.append("--short")
    out, err = run_git(repo, cmd)
    if err:
        return err
    return out.strip() or "Nothing to report — working tree is clean."


def handle_git_log(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    max_count = int(args.get("max_count", 20))
    branch = args.get("branch", "HEAD")
    author = args.get("author")
    since = args.get("since")
    oneline = args.get("oneline", True)

    cmd = ["log", f"-{max_count}", branch]
    if oneline:
        cmd.append("--oneline")
    else:
        cmd += ["--format=%C(auto)%h %ad %an%n%s%n%b", "--date=short"]
    if author:
        cmd.append(f"--author={author}")
    if since:
        cmd.append(f"--since={since}")

    out, err = run_git(repo, cmd)
    if err:
        return err
    return out.strip() or "No commits found."


def handle_git_diff(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    staged = args.get("staged", False)
    commit = args.get("commit")
    path = args.get("path")

    cmd = ["diff"]
    if staged:
        cmd.append("--cached")
    if commit:
        cmd.append(commit)
    if path:
        cmd += ["--", path]

    out, err = run_git(repo, cmd)
    if err:
        return err
    return out.strip() or "No differences found."


def handle_git_branch(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    all_branches = args.get("all", False)
    verbose = args.get("verbose", False)

    cmd = ["branch"]
    if all_branches:
        cmd.append("--all")
    if verbose:
        cmd.append("--verbose")

    out, err = run_git(repo, cmd)
    if err:
        return err
    return out.strip() or "No branches found."


def handle_git_show(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    commit = args.get("commit", "HEAD")
    stat = args.get("stat", False)

    cmd = ["show", commit]
    if stat:
        cmd.append("--stat")

    out, err = run_git(repo, cmd)
    if err:
        return err
    return out.strip()


def handle_git_blame(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    file = args["file"]
    line_start = args.get("line_start")
    line_end = args.get("line_end")

    cmd = ["blame"]
    if line_start and line_end:
        cmd += [f"-L{line_start},{line_end}"]
    elif line_start:
        cmd += [f"-L{line_start},+1"]
    cmd.append(file)

    out, err = run_git(repo, cmd)
    if err:
        return err
    return out.strip()


def handle_git_pull(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    rebase = args.get("rebase", False)

    cmd = ["pull"]
    if rebase:
        cmd.append("--rebase")

    out, err = run_git(repo, cmd, timeout=120)
    if err:
        return err
    return out.strip() or "Already up to date."


def handle_git_fetch(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    remote = args.get("remote", "origin")
    prune = args.get("prune", False)

    cmd = ["fetch", remote]
    if prune:
        cmd.append("--prune")

    out, err = run_git(repo, cmd, timeout=120)
    if err:
        return err
    return out.strip() or "Fetch completed — no output."


def handle_git_reset(args: dict) -> str:
    series = args["series"]
    repo = str(repo_path_for_series(series))
    commit = args.get("commit", "HEAD")
    hard = args.get("hard", False)

    cmd = ["reset"]
    if hard:
        cmd.append("--hard")
    cmd.append(commit)

    out, err = run_git(repo, cmd, timeout=60)
    if err:
        return err
    return out.strip() or "Reset completed — no output."


TOOL_HANDLERS = {
    "git_status": handle_git_status,
    "git_log": handle_git_log,
    "git_diff": handle_git_diff,
    "git_branch": handle_git_branch,
    "git_show": handle_git_show,
    "git_blame": handle_git_blame,
    "git_pull": handle_git_pull,
    "git_fetch": handle_git_fetch,
    "git_reset": handle_git_reset,
}


# ---------------------------------------------------------------------------
# MCP JSON-RPC server (stdio transport)
# ---------------------------------------------------------------------------

def send(message: dict) -> None:
    """Write a JSON-RPC message to stdout."""
    line = json.dumps(message)
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def error_response(request_id, code: int, message: str) -> dict:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {"code": code, "message": message},
    }


def success_response(request_id, result: dict) -> dict:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": result,
    }


def handle_request(request: dict) -> dict | None:
    """Dispatch a single JSON-RPC request and return the response (or None for notifications)."""
    method = request.get("method", "")
    params = request.get("params", {})
    req_id = request.get("id")  # None means this is a notification

    # --- Lifecycle ---
    if method == "initialize":
        return success_response(req_id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "git-mcp-server", "version": "1.0.0"},
        })

    if method == "notifications/initialized":
        return None  # notification, no response

    if method == "ping":
        return success_response(req_id, {})

    # --- Tool discovery ---
    if method == "tools/list":
        return success_response(req_id, {"tools": TOOLS})

    # --- Tool execution ---
    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments", {})

        handler = TOOL_HANDLERS.get(tool_name)
        if handler is None:
            return error_response(req_id, -32601, f"Unknown tool: {tool_name}")

        try:
            output = handler(tool_args)
        except KeyError as exc:
            return error_response(req_id, -32602, f"Missing required argument: {exc}")
        except Exception as exc:  # noqa: BLE001
            return error_response(req_id, -32603, f"Internal error: {exc}")

        return success_response(req_id, {
            "content": [{"type": "text", "text": output}],
        })

    # --- Unknown method ---
    if req_id is not None:
        return error_response(req_id, -32601, f"Method not found: {method}")
    return None  # unknown notification — ignore


def main() -> None:
    for raw_line in sys.stdin:
        raw_line = raw_line.strip()
        if not raw_line:
            continue

        try:
            request = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            send(error_response(None, -32700, f"Parse error: {exc}"))
            continue

        response = handle_request(request)
        if response is not None:
            send(response)


if __name__ == "__main__":
    main()
