#!/usr/bin/env python3
"""project_scanner.py

Simple CLI to:
 - list directory contents like `ls -la`
 - scan for binary/executable files
 - scan git history for a pattern

Usage examples:
  python project_scanner.py --list
  python project_scanner.py --scan-bins --path ./src --output json
  python project_scanner.py --scan-history --pattern "TODO" --output text
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import subprocess
import time
from typing import List, Dict, Any, Optional


def human_size(n: int) -> str:
    for unit in ["B", "K", "M", "G", "T"]:
        if n < 1024:
            return f"{n:.0f}{unit}"
        n /= 1024
    return f"{n:.0f}P"


def mode_to_str(mode: int) -> str:
    perms = []
    flags = [(stat.S_IRUSR, 'r'), (stat.S_IWUSR, 'w'), (stat.S_IXUSR, 'x'),
             (stat.S_IRGRP, 'r'), (stat.S_IWGRP, 'w'), (stat.S_IXGRP, 'x'),
             (stat.S_IROTH, 'r'), (stat.S_IWOTH, 'w'), (stat.S_IXOTH, 'x')]
    for i, (mask, ch) in enumerate(flags):
        perms.append(ch if (mode & mask) else '-')
    # basic file type char
    if stat.S_ISDIR(mode):
        ftype = 'd'
    elif stat.S_ISLNK(mode):
        ftype = 'l'
    else:
        ftype = '-'
    return ftype + ''.join(perms)


def list_dir(path: str, recursive: bool = False) -> List[Dict[str, Any]]:
    results = []
    for root, dirs, files in os.walk(path):
        entries = dirs + files
        for name in entries:
            full = os.path.join(root, name)
            try:
                st = os.lstat(full)
            except OSError:
                continue
            info = {
                'path': os.path.relpath(full, path),
                'mode': mode_to_str(st.st_mode),
                'size': st.st_size,
                'mtime': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st.st_mtime)),
            }
            results.append(info)
        if not recursive:
            break
    return results


def detect_bin_type(path: str) -> Optional[str]:
    """Return a short guess of binary type, or None if not considered a binary."""
    # quick extension check for Windows
    lower = path.lower()
    _, ext = os.path.splitext(lower)
    if ext in ('.exe', '.dll', '.com', '.bat', '.ps1'):
        return ext.lstrip('.')
    try:
        with open(path, 'rb') as fh:
            head = fh.read(4)
            if head.startswith(b'\x7fELF'):
                return 'elf'
            if head.startswith(b'MZ'):
                return 'pe'
            if head.startswith(b'#!'):
                return 'script'
            if head.startswith(b'\xca\xfe\ba\xbe'):
                return 'class'  # Java class/magic
    except Exception:
        return None
    # finally consider executable bit on Unix
    try:
        if os.access(path, os.X_OK):
            return 'executable'
    except Exception:
        pass
    return None


def scan_bins(path: str, recursive: bool = True) -> List[Dict[str, Any]]:
    bins = []
    for root, dirs, files in os.walk(path):
        for name in files:
            full = os.path.join(root, name)
            bt = detect_bin_type(full)
            if bt:
                try:
                    st = os.stat(full)
                except OSError:
                    continue
                bins.append({
                    'path': os.path.relpath(full, path),
                    'type': bt,
                    'size': st.st_size,
                    'mode': mode_to_str(st.st_mode),
                })
        if not recursive:
            break
    return bins


def is_git_repo(path: str) -> bool:
    try:
        r = subprocess.run(['git', 'rev-parse', '--is-inside-work-tree'], cwd=path, capture_output=True, text=True)
        return r.returncode == 0 and r.stdout.strip() == 'true'
    except FileNotFoundError:
        return False


def scan_history(path: str, pattern: str) -> str:
    """Search git history for a pattern (requires git).

    Returns the raw output of the git command (which can be large).
    """
    if not is_git_repo(path):
        return 'Not a git repository or git not available.'
    # Use git grep with all revisions (may be fast enough for typical repos)
    cmd = f'git grep -n --untracked --no-color -e "{pattern}" $(git rev-list --all)'
    try:
        out = subprocess.run(cmd, cwd=path, shell=True, capture_output=True, text=True)
        if out.returncode == 0 or out.stdout:
            return out.stdout
        else:
            return out.stderr or 'No matches found.'
    except Exception as exc:
        return f'Git grep failed: {exc}'


def print_text_list(items: List[Dict[str, Any]]):
    for it in items:
        print(f"{it.get('mode','?')}\t{human_size(it.get('size',0))}\t{it.get('mtime','')}	{it.get('path')}")


def main():
    parser = argparse.ArgumentParser(description='Project scanner: list files, detect binaries, scan git history')
    parser.add_argument('--path', '-p', default='.', help='Path to scan (default: .)')
    parser.add_argument('--recursive', action='store_true', help='Recurse into directories')
    parser.add_argument('--list', action='store_true', help='List directory contents (ls -la like)')
    parser.add_argument('--scan-bins', action='store_true', help='Find binaries / executables')
    parser.add_argument('--scan-history', action='store_true', help='Scan git history for a pattern')
    parser.add_argument('--pattern', help='Pattern to search for in git history (used with --scan-history)')
    parser.add_argument('--output', choices=['text','json'], default='text', help='Output format')

    args = parser.parse_args()
    path = args.path

    if args.list:
        items = list_dir(path, recursive=args.recursive)
        if args.output == 'json':
            print(json.dumps(items, indent=2, ensure_ascii=False))
        else:
            print_text_list(items)

    if args.scan_bins:
        items = scan_bins(path, recursive=args.recursive)
        if args.output == 'json':
            print(json.dumps(items, indent=2, ensure_ascii=False))
        else:
            if not items:
                print('No binaries/executables found.')
            else:
                for it in items:
                    print(f"{it['type']:8} {it['mode']} {human_size(it['size']):6} {it['path']}")

    if args.scan_history:
        if not args.pattern:
            print('Use --pattern to give a pattern to search in git history.')
            return
        out = scan_history(path, args.pattern)
        if args.output == 'json':
            # We can't easily structure the git grep output; return raw under a key
            print(json.dumps({'pattern': args.pattern, 'raw': out}, indent=2, ensure_ascii=False))
        else:
            print(out)


if __name__ == '__main__':
    main()
