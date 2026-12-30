#!/usr/bin/env python3
"""
Hermes Agent Profile Backup Script
Runs periodically to sync live profiles to the GitHub backup repo.
"""
import os
import shutil
import subprocess
import sys
import datetime
from pathlib import Path

# Configuration
HERMES_HOME = Path(r"C:\Users\DanRighter\AppData\Local\hermes")
PROFILES_DIR = HERMES_HOME / "profiles"
BACKUP_ROOT = Path(r"C:\Users\DanRighter\hermes-profiles-backup")
SSH_KEY = Path(r"C:\Users\DanRighter\.ssh\id_ed25519_hermes")
LOG_FILE = BACKUP_ROOT / "backup.log"
GITIGNORE = Path(r"C:/Users/DanRighter/AppData/Local/hermes/profiles/.gitignore")

# Profiles to back up (legacy + canonical). "default" is the main
# ~/.hermes profile home and is handled specially in main().
PROFILES = [
    "default", "pm", "sm", "ba", "customer-relations", "resource-manager", "workbot",
    "dashboard-developer", "desktop-developer", "netadmin", "technical-writer",
    "helpdesk", "research-assistant",
]

# Paths that should NEVER be backed up (secrets, runtime state)
EXCLUDE_DIRS = {
    ".env", ".env.*", "state.db", "state.db-*",
    "state", "gateway_state.json", "gateway.pid", "gateway.lock",
    "logs", "sessions", "cache", "attachments", "assets", "output",
    "models_dev_cache.json", "projects.db", "provider_models_cache.json",
    "events.db", ".hermes", "backups",
}

EXCLUDE_FILES = {
    ".env", ".env.*", "*.env",
    "state.db", "state.db-*",
    "gateway_state.json", "gateway.pid", "gateway.lock",
    "gateway-stdio.log", "gateway-starts.log",
    "models_dev_cache.json", "projects.db", "provider_models_cache.json",
    "events.db",
}


def log(msg):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass


def should_exclude(name):
    """Check if a file/dir name matches exclusion patterns."""
    for pattern in EXCLUDE_DIRS:
        if name == pattern or (pattern.endswith("*") and name.startswith(pattern[:-1])):
            return True
    for pattern in EXCLUDE_FILES:
        if name == pattern or (pattern.endswith("*") and name.startswith(pattern[:-1])):
            return True
    return False


def copy_profile(src_profile_dir: Path, dst_profile_dir: Path, is_default: bool = False):
    """Copy a profile's relevant files to the backup directory."""
    if not src_profile_dir.exists():
        log(f"SKIP {src_profile_dir.name}: source not found")
        return 0

    dst_profile_dir.mkdir(parents=True, exist_ok=True)
    total_bytes = 0
    copied = []

    # Direct files to copy
    direct_files = ["config.yaml", "SOUL.md"]
    for fname in direct_files:
        src = src_profile_dir / fname
        dst = dst_profile_dir / fname
        if src.exists() and not should_exclude(fname):
            shutil.copy2(str(src), str(dst))
            copied.append(fname)
            total_bytes += src.stat().st_size

    # Subdirectories to copy (skip EXCLUDE_DIRS — copying then deleting them
    # just wastes I/O and changes parent dir mtimes, forcing a full git rescan)
    def _ignore_excluded(directory, names):
        """Drop excluded names during copytree so secrets never land in backup."""
        ignored = set(shutil.ignore_patterns('output', '*.db')(directory, names))
        ignored.update(n for n in names if should_exclude(n))
        return sorted(ignored)

    subdirs = ["skills", "cron", "platforms", "plans"]
    if is_default:
        # The default profile home contains the canonical profiles/ dir
        subdirs.append("profiles")
    for subdir in subdirs:
        src_subdir = src_profile_dir / subdir
        dst_subdir = dst_profile_dir / subdir
        if src_subdir.exists() and src_subdir.is_dir():
            # Remove existing destination
            if dst_subdir.exists():
                shutil.rmtree(str(dst_subdir))
            shutil.copytree(str(src_subdir), str(dst_subdir), ignore=_ignore_excluded)
            # Scrub any excluded leftovers already present in the destination
            for root, dirs, files in os.walk(str(dst_subdir)):
                for name in list(dirs) + list(files):
                    if should_exclude(name):
                        path = Path(root) / name
                        if path.is_dir():
                            shutil.rmtree(str(path))
                        else:
                            path.unlink()
            # Count what we copied
            for root, dirs, files in os.walk(str(dst_subdir)):
                for f in files:
                    fp = Path(root) / f
                    if not should_exclude(f):
                        total_bytes += fp.stat().st_size
            copied.append(f"{subdir}/")

    # Remove excluded files/dirs from destination (including nested ones)
    for item in list(dst_profile_dir.iterdir()):
        if should_exclude(item.name):
            if item.is_dir():
                shutil.rmtree(str(item))
            else:
                item.unlink()

    log(f"BACKED UP {src_profile_dir.name}: {copied} ({total_bytes/1024:.1f} KB)")
    return total_bytes


def git_push():
    """Push changes to the remote repo."""
    env = os.environ.copy()
    # SSH command for Windows - use Unix-style path for Git Bash compatibility
    ssh_key_str = str(SSH_KEY).replace('\\', '/')
    env["GIT_SSH_COMMAND"] = f'ssh -i "{ssh_key_str}" -o ConnectTimeout=15 -o StrictHostKeyChecking=no -o BatchMode=yes'
    env["GIT_TERMINAL_PROMPT"] = "0"
    # Remove any stale lock files
    for lock_file in ["index.lock", "HEAD.lock"]:
        lock_path = BACKUP_ROOT / ".git" / lock_file
        if lock_path.exists():
            lock_path.unlink()
            log(f"Removed stale lock file: {lock_file}")
    # Check refs/heads/master.lock separately (nested path)
    master_lock = BACKUP_ROOT / ".git" / "refs" / "heads" / "master.lock"
    if master_lock.exists():
        master_lock.unlink()
        log("Removed stale lock file: refs/heads/master.lock")

    step = "git operation"
    try:
        step = "git add"
        result = subprocess.run(
            ["git", "add", "-A"],
            cwd=str(BACKUP_ROOT),
            capture_output=True, text=True, timeout=300, env=env
        )
        if result.returncode != 0:
            log(f"git add failed: {result.stderr}")
            return False

        # Check if there's anything to commit
        step = "git diff"
        result = subprocess.run(
            ["git", "diff", "--cached", "--quiet"],
            cwd=str(BACKUP_ROOT),
            capture_output=True, text=True, timeout=60, env=env
        )
        if result.returncode == 0:
            log("No changes to commit — skipping push")
            return True  # Nothing changed is still success

        commit_msg = f"Automated backup: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
        step = "git commit"
        result = subprocess.run(
            ["git", "commit", "-m", commit_msg],
            cwd=str(BACKUP_ROOT),
            capture_output=True, text=True, timeout=120, env=env
        )
        if result.returncode != 0:
            log(f"git commit failed: {result.stderr}")
            return False

        log(f"Committed: {commit_msg}")

        step = "git push"
        result = subprocess.run(
            ["git", "push", "origin", "HEAD"],
            cwd=str(BACKUP_ROOT),
            capture_output=True, text=True, timeout=900, env=env
        )
        if result.returncode != 0:
            log(f"git push FAILED: {result.stderr}")
            return False

        log(f"PUSHED to origin/master")
        return True
    except subprocess.TimeoutExpired:
        log(f"{step} timed out")
        # Clean up lock file that may have been left behind
        lock_path = BACKUP_ROOT / ".git" / "index.lock"
        if lock_path.exists():
            try:
                lock_path.unlink()
            except Exception:
                pass
        return False
    except Exception as e:
        log(f"git push error: {type(e).__name__}: {e}")
        return False


def main():
    log("=" * 60)
    log("Hermes Profile Backup Starting")

    total_size = 0
    profiles_count = 0

    for profile_name in PROFILES:
        is_default = (profile_name == "default")
        if is_default:
            # The default profile lives at the ~/.hermes profile home
            src = Path(r"C:\Users\DanRighter\.hermes")
            dst = BACKUP_ROOT / "default"
        else:
            src = PROFILES_DIR / profile_name
            dst = BACKUP_ROOT / profile_name
        size = copy_profile(src, dst, is_default)
        total_size += size
        if size > 0 or (src.exists() and any(src.iterdir())):
            profiles_count += 1

    log(f"Total: {profiles_count} profiles, {total_size/1024:.1f} KB copied")

    # Push to GitHub
    success = git_push()

    if success:
        log("Backup completed successfully")
        sys.exit(0)
    else:
        log("Backup completed with push issues — check log")
        sys.exit(1)


if __name__ == "__main__":
    main()