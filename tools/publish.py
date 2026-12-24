"""Puts Hex Defense on GitHub: the source as it is in main, and the finished Deck build as a release the Deck can get.

    python tools/publish.py --dry        every check, nothing leaves this PC
    python tools/publish.py              source and Deck build
    python tools/publish.py --source     only the source

The public repo has a history of its own, one commit for each time this ran: the working history here names a private
email address and stays at home. Build first (python tools/build_deck.py): the build must be of the very commit that is
published. Stops when a file or the archive names this PC or its user (tools/privacy_check.py) or holds a key.
"""
import argparse
import os
import re
import subprocess
import sys

import privacy_check

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "munkeemann/hex-defense"
WHO = {"NAME": "munkeemann", "EMAIL": "46854826+munkeemann@users.noreply.github.com"}
BRANCH = "refs/heads/public"          # what is on GitHub as main
OUT = os.path.normpath(os.path.join(ROOT, "..", "builds", "steamdeck-hex-defense"))
KEY = re.compile(rb"sk_[a-f0-9]{40}|AIza[0-9A-Za-z_-]{35}|AQ\.[0-9A-Za-z_-]{40}|msy_[A-Za-z0-9]{30}|gh[pous]_[A-Za-z0-9]{36}|github_pat_\w{40}|-----BEGIN [A-Z ]*PRIVATE KEY")


def run(*a, **k):
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", cwd=ROOT, **k)
    if r.returncode:
        sys.exit("%s failed:\n%s" % (" ".join(a[:3]), r.stderr.strip()))
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--source", action="store_true")
    ap.add_argument("--say", default="", help="what is new, for the commit and the release")
    a = ap.parse_args()
    if run("git", "status", "--porcelain"):
        sys.exit("There are changes that are not committed (or files nobody knows). Nothing was published.")
    head = run("git", "rev-parse", "HEAD")
    if head != run("git", "rev-parse", "main"):
        sys.exit("This is not main. Nothing was published.")

    files = privacy_check.tracked_files()
    build, version = [], ""
    if not a.source:
        with open(os.path.join(OUT, "HexDefense", "version.txt"), encoding="utf-8") as f:
            version = f.readline().strip()
        if not version.endswith("(%s)" % head[:7]):
            sys.exit("The build is version %s, main is %s. Build first: python tools/build_deck.py" % (version, head[:7]))
        build = [os.path.join(OUT, "download", n) for n in ("HexDefense.tar.gz", "latest.txt", "update.sh")]
    bad = privacy_check.check_files(files + build)
    for f in files + build:
        with open(f, "rb") as h:
            if KEY.search(h.read()):
                bad.append((f, ["a key"]))
    if bad:
        sys.exit("\n".join("%s: %s" % (w, ", ".join(h)) for w, h in bad) + "\nNothing was published.")
    print("%d files and the build are clean." % len(files))

    say = a.say or run("git", "log", "-1", "--format=%s")
    tree = run("git", "rev-parse", "HEAD^{tree}")
    old = subprocess.run(["git", "rev-parse", "-q", "--verify", BRANCH], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    if a.dry:
        return print("Dry run: nothing left this PC.")
    if not old or run("git", "rev-parse", old + "^{tree}") != tree:
        env = dict(os.environ, **{"GIT_%s_%s" % (r, k): v for r in ("AUTHOR", "COMMITTER") for k, v in WHO.items()})
        new = run("git", "commit-tree", tree, *(["-p", old] if old else []), "-m", say + "\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>", env=env)
        run("git", "update-ref", BRANCH, new)
    run("git", "push", "https://github.com/%s.git" % REPO, BRANCH + ":refs/heads/main")
    print("The source is on https://github.com/" + REPO)
    if build:
        tag = "build-" + re.sub(r"\D+", "-", version[:16])
        run("gh", "release", "create", tag, *build, "--repo", REPO, "--target", "main", "--latest", "--title", "Hex Defense " + version[:16],
            "--notes", say + "\n\nSteam Deck, in Konsole (Desktop Mode):\n```\ncurl -L https://github.com/%s/releases/latest/download/update.sh | bash\n```" % REPO)
        print("The Deck can get version %s." % version)


if __name__ == "__main__":
    main()
