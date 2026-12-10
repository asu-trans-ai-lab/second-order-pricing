"""Fetch the data that the repository does not carry, and check it.

    python data/fetch_data.py            # RAS 2026, release v2.1, from its GitHub mirror (about 17 MB)
    python data/fetch_data.py --from DIR # copy from a local copy laid out as below, then check

RAS 2026 (Li and Zhou 2026, release v2.1). INFORMS RAS 2026 Problem Solving Competition data, mirrored with
checksums at https://github.com/asu-trans-ai-lab/RAS2026-PSC (tag v2.1). Only the files Lesson 9 and Section 6.2
need are taken:
    data/ras2026/repo/datasets/DATASET_README.md
    data/ras2026/repo/datasets/l1/{node,demand,setting}.csv
    data/ras2026/dist/yard_to_yard_min_distance.csv.zip
Each file is checked against data/ras2026.SHA256SUMS. The first run of Lesson 9 also writes a distance cache,
data/ras2026/cache/ (about 9 MB).

The OR-Library generalized assignment instances (Beasley) and the AMO and GAP teaching instances are small and
ship in data/instances/. The single-source facility location instances of Holmberg, Ronnqvist and Yuan (1999),
used only by experiments/cfl/cfl_solve.py for two rows of Table 18, are not fetched: set SSCFL_DIR to a folder
holding them (files p1 ... p71).
"""
import hashlib, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, "ras2026")
MIRROR = "https://github.com/asu-trans-ai-lab/RAS2026-PSC"
TAG = "v2.1"
FILES = {  # path in the mirror -> path under data/ras2026
    "datasets/DATASET_README.md": "repo/datasets/DATASET_README.md",
    "datasets/l1/node.csv": "repo/datasets/l1/node.csv",
    "datasets/l1/demand.csv": "repo/datasets/l1/demand.csv",
    "datasets/l1/setting.csv": "repo/datasets/l1/setting.csv",
    "datasets/yard_to_yard_min_distance.csv.zip": "dist/yard_to_yard_min_distance.csv.zip",
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check():
    want = {}
    for line in open(os.path.join(HERE, "ras2026.SHA256SUMS")):
        d, p = line.split()
        want[os.path.normpath(p)] = d
    bad = []
    for p, d in want.items():
        f = os.path.join(DEST, p)
        if not os.path.exists(f) or sha(f) != d:
            bad.append(p)
    return bad


def present():
    return not check()


def fetch(src=None):
    if present():
        print("RAS 2026 data present and checked:", DEST)
        return 0
    if src:
        for a, b in FILES.items():
            for cand in (os.path.join(src, b), os.path.join(src, a)):
                if os.path.exists(cand):
                    os.makedirs(os.path.dirname(os.path.join(DEST, b)), exist_ok=True)
                    shutil.copy2(cand, os.path.join(DEST, b))
                    break
    else:
        tmp = tempfile.mkdtemp()
        run = lambda *a: subprocess.run(a, check=True, cwd=tmp)
        print("cloning", MIRROR, "at", TAG, "(only the files needed)")
        run("git", "clone", "-q", "--depth", "1", "--branch", TAG, "--filter=blob:none", "--no-checkout", MIRROR, "m")
        subprocess.run(["git", "checkout", "-q", "HEAD", "--"] + list(FILES), check=True, cwd=os.path.join(tmp, "m"))
        for a, b in FILES.items():
            os.makedirs(os.path.dirname(os.path.join(DEST, b)), exist_ok=True)
            shutil.copy2(os.path.join(tmp, "m", a), os.path.join(DEST, b))
        shutil.rmtree(tmp, ignore_errors=True)
    bad = check()
    if bad:
        print("checksum mismatch or missing:", bad)
        return 1
    print("RAS 2026 data fetched and checked:", DEST)
    return 0


if __name__ == "__main__":
    src = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else None
    sys.exit(fetch(src))
