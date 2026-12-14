#!/usr/bin/env python3
"""Copy Mima's legal documents from the desktop repo, at one commit.

    python3 tools/sync_legal.py              # desktop main, as it is now
    python3 tools/sync_legal.py v0.9.0       # a tag, a branch or a commit
    python3 tools/sync_legal.py --no-build   # copy only; don't rebuild the pages

The Privacy Notice and the Terms of Use are written in mima-social/desktop
(legal/privacy-notice.md and legal/terms-of-use.md). That repo is the source
of truth and it is private, so Netlify cannot read it: this script copies the
two files into legal-src/ and the copies are committed. It never edits them.

It resolves the ref to a commit, fetches both files at that commit with
`gh api`, and writes them byte for byte, with legal-src/source.json recording
the commit and each document's `revision` and `lastUpdated`. Then it runs
learn-src/build.py, which makes /privacy/ and /terms/ from the copies.

It refuses, and writes nothing, when a document's front matter has no
`revision` or `lastUpdated` (or another field the pages need), or when the
"Last updated" line in its text names a different day.

Needs `gh`, signed in to an account that can read mima-social/desktop.
"""

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "learn-src"))
import build  # noqa: E402

DESKTOP = "mima-social/desktop"
FOLDER = "legal"  # where the documents live in the desktop repo


class SyncError(Exception):
    """The sync cannot go ahead. Nothing was written."""


def gh(*args):
    try:
        done = subprocess.run(["gh", "api", *args], capture_output=True, check=False)
    except FileNotFoundError:
        raise SyncError("`gh` is not installed. The desktop repo is private, so the sync needs it.")
    if done.returncode:
        raise SyncError(f"gh api {' '.join(args)} failed: {done.stderr.decode().strip()}")
    return done.stdout.decode()


def resolve(ref):
    """The commit `ref` points at now, and when it was committed."""
    commit = json.loads(gh(f"repos/{DESKTOP}/commits/{ref}"))
    return commit["sha"], commit["commit"]["committer"]["date"]


def fetch(sha, path):
    """One file from the desktop repo at a commit, exactly as stored."""
    return gh(f"repos/{DESKTOP}/contents/{path}?ref={sha}", "-H", "Accept: application/vnd.github.raw")


def sync(ref="main", out=build.LEGAL_SRC, resolve=resolve, fetch=fetch):
    """Fetch every legal document at the commit `ref` names and write it to
    `out` with source.json. Checks all of them before writing any."""
    sha, committed = resolve(ref)
    record = {"repo": DESKTOP, "ref": ref, "commit": sha, "committedAt": committed, "documents": {}}
    texts = {}
    for doc in build.LEGAL:
        path = f"{FOLDER}/{doc['file']}"
        text = fetch(sha, path)
        try:
            parsed = build.legal_doc(text, doc)
        except ValueError as e:
            raise SyncError(f"{DESKTOP}@{sha[:7]} {path}: {e}. Nothing was written.")
        texts[doc["file"]] = text
        record["documents"][doc["file"]] = {
            "path": path, "title": parsed["title"], "revision": parsed["revision"],
            "lastUpdated": parsed["lastUpdated"], "sha256": hashlib.sha256(text.encode()).hexdigest()}
    out.mkdir(parents=True, exist_ok=True)
    for name, text in texts.items():
        (out / name).write_bytes(text.encode())
    (out / "source.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def main():
    parser = argparse.ArgumentParser(description="Copy the legal documents from the desktop repo and rebuild their pages.")
    parser.add_argument("ref", nargs="?", default="main", help="a desktop branch, tag or commit (default: main)")
    parser.add_argument("--no-build", action="store_true", help="copy the files but don't run learn-src/build.py")
    args = parser.parse_args()
    try:
        record = sync(args.ref)
    except SyncError as e:
        sys.exit(str(e))
    print(f"Synced from {DESKTOP}@{record['commit']} ({args.ref}, committed {record['committedAt']}):")
    for name, doc in record["documents"].items():
        day = build.long_date(build.datetime.date.fromisoformat(doc["lastUpdated"]))
        print(f"  {name}: revision {doc['revision']}, last updated {day}")
    if not args.no_build:
        build.main()
    print("Check `git diff legal-src/`, then commit legal-src/ with the rebuilt pages.")


if __name__ == "__main__":
    main()
