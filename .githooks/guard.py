#!/usr/bin/env python3
"""Repository guard, run by .githooks/pre-commit, .githooks/commit-msg and the publishing workflow.

Blocks:
  1. embedded provenance metadata (C2PA) in any file, images included;
  2. words from a private list in text files and commit messages (the list is kept
     as SHA-256 prefixes, so the words themselves do not appear in the repository);
  3. commit trailers that add co-authors;
  4. a commit author other than the owner's GitHub address;
  5. on the owner's computer: any file identical to a file received on request.

Usage:
  python3 .githooks/guard.py            check staged files and the author (pre-commit)
  python3 .githooks/guard.py --all      check every tracked file (publishing workflow)
  python3 .githooks/guard.py --msg F    check the commit message in file F (commit-msg)
  python3 .githooks/guard.py --log R    check the messages of the commits in range R
  python3 .githooks/guard.py --dir D    check every file in folder D (no git needed)
"""
import hashlib
import os
import re
import subprocess
import sys

OWNER = "204414890+ElviraGD-lab@users.noreply.github.com"
WORDS = {
    "c857d09db23e6822", "c70eca6b0f88f44d", "60965168ce762e94", "7d3194f79e645c42",
    "3ea125d0bff386e6", "61cd5a476b1d8286", "a1312fd2c7ff2424", "13e2af70377489e2",
}
# Built from parts so that this file does not match its own pattern.
_TAG = b"c2" + b"pa"
METADATA = re.compile(re.escape(_TAG) + rb"\.|xmlns:" + re.escape(_TAG))
WORD = re.compile(r"[A-Za-z]+|[\u0400-\u04FF]+")
TRAILER = re.compile(r"(?im)^\s*co-authored-by:(?!.*dependabot)")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True).stdout


# Files received on request may not enter any repository. Checked only on the owner's
# computer, where the folders exist; one file is published with permission (SHA-256 below).
PROTECTED_DIRS = [os.path.expanduser("~/geodata/pajares/data/received"),
                  os.path.expanduser("~/geodata/pajares/data/restricted")]
PUBLISHED_WITH_PERMISSION = {"4d9284d22c24471165e1af2bd80f72f6340c844b9fc2b10b5ff205e77c4f893f"}
_protected = None


def protected_hashes():
    global _protected
    if _protected is None:
        _protected = {}
        for top in PROTECTED_DIRS:
            for dirpath, _, files in os.walk(top):
                for f in files:
                    if f == ".DS_Store":
                        continue
                    p = os.path.join(dirpath, f)
                    try:
                        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
                    except OSError:
                        continue
                    if h not in PUBLISHED_WITH_PERMISSION:
                        _protected[h] = os.path.relpath(p, os.path.dirname(top))
    return _protected


def private_words(text):
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        for w in WORD.findall(line):
            if hashlib.sha256(w.lower().encode()).hexdigest()[:16] in WORDS:
                found.append((n, w))
    return found


def check_file(name, data):
    problems = []
    if METADATA.search(data):
        problems.append(f"{name}: embedded C2PA metadata (clean the file before committing)")
    source = protected_hashes().get(hashlib.sha256(data).hexdigest())
    if source:
        problems.append(f"{name}: identical to a file received on request ({source}); see REGISTER")
    if b"\0" not in data[:8000]:
        text = data.decode("utf-8", errors="replace")
        for n, w in private_words(text):
            problems.append(f"{name}, line {n}: word not allowed in this repository: {w}")
    return problems


def check_message(text, label):
    problems = []
    body = "\n".join(l for l in text.splitlines() if not l.startswith("#"))
    if TRAILER.search(body):
        problems.append(f"{label}: co-author trailer is not allowed")
    for n, w in private_words(body):
        problems.append(f"{label}, line {n}: word not allowed in commit messages: {w}")
    return problems


def main(argv):
    problems = []
    if argv[:1] == ["--msg"]:
        problems += check_message(open(argv[1], encoding="utf-8", errors="replace").read(), "commit message")
    elif argv[:1] == ["--log"]:
        for sha in git("rev-list", argv[1]).decode().split():
            msg = git("log", "-1", "--format=%B", sha).decode("utf-8", "replace")
            problems += check_message(msg, f"commit {sha[:7]}")
    elif argv[:1] == ["--dir"]:
        for dirpath, dirs, files in os.walk(argv[1]):
            dirs[:] = [d for d in dirs if d != ".git"]
            for f in files:
                if f != ".DS_Store":
                    p = os.path.join(dirpath, f)
                    problems += check_file(os.path.relpath(p, argv[1]), open(p, "rb").read())
    elif argv[:1] == ["--all"]:
        for name in git("ls-files", "-z").decode("utf-8", "replace").split("\0"):
            if name:
                problems += check_file(name, open(name, "rb").read())
    else:
        names = git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").decode("utf-8", "replace")
        for name in names.split("\0"):
            if name:
                problems += check_file(name, git("show", f":{name}"))
        ident = git("var", "GIT_AUTHOR_IDENT").decode("utf-8", "replace")
        if f"<{OWNER}>" not in ident:
            problems.append(f"author must be Elvira Gayanova <{OWNER}>, not: {ident.rsplit('>', 1)[0]}>")
    for p in problems:
        print("Blocked:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
