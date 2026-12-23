"""Scan everything git would publish for keys and phone numbers. Prints file names only.

Checks tracked, staged and untracked (not ignored) files, plus every commit, for key patterns
and for the exact values held in .env.
"""
import re
import subprocess
import sys

from envfile import ROOT, load

PATTERN = re.compile(rb"mesa-s1-[A-Za-z0-9]{6,}|bn-[A-Za-z0-9]{8,}|\+91[0-9]{10}")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def secrets():
    env = load()
    found = []
    for name in ("MESA_API_KEY", "BOLNA_API_KEY", "TRANSFER_NUMBER"):
        value = env.get(name, "")
        if name == "TRANSFER_NUMBER":
            value = re.sub(r"\D", "", value)[-10:]
        if value.lower().startswith("bearer "):
            value = value[7:]
        if len(value) >= 8:
            found.append(value.encode())
    return found


def bad(blob, values):
    return bool(PATTERN.search(blob)) or any(v in blob for v in values)


def main():
    values = secrets()
    hits = []
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0")
    for raw in filter(None, names):
        path = ROOT / raw.decode()
        if path.is_file() and bad(path.read_bytes(), values):
            hits.append(f"working file: {raw.decode()}")
    for line in git("rev-list", "--all", "--objects").splitlines():
        sha, _, name = line.partition(b" ")
        if name and git("cat-file", "-t", sha.decode()).strip() == b"blob" \
                and bad(git("cat-file", "blob", sha.decode()), values):
            hits.append(f"in git history: {name.decode()}")
    if hits:
        print("SECRET SCAN FAILED. Do not push.")
        print("\n".join(hits))
        sys.exit(1)
    print(f"secret scan clean ({len([n for n in names if n])} files, history included)")


if __name__ == "__main__":
    main()
