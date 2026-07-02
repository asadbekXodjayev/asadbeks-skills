#!/usr/bin/env python3
"""QA test ledger: tracks which features were tested at which commit.

Commands:
  init                       Create qa/test-ledger.json (optionally seed features)
  scope                      Show what needs testing: NEW / CHANGED / UNTESTED / FAILED
  status                     Coverage overview
  add --feature N --files a,b,c [--desc D]
  record --feature N --result pass|fail [--bugs K] [--notes T]

The ledger lives at <repo>/qa/test-ledger.json. A feature maps to one or more
source files/globs; `scope` marks a feature CHANGED if any mapped file changed
(per `git diff --name-only <tested_commit>..HEAD`) since it was last tested.
Run from anywhere inside the git repo. Pure stdlib.
"""
import argparse
import fnmatch
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

LEDGER_REL = os.path.join("qa", "test-ledger.json")


def sh(args, cwd=None):
    r = subprocess.run(args, capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def repo_root():
    try:
        return sh(["git", "rev-parse", "--show-toplevel"])
    except Exception:
        sys.exit("Not inside a git repository. Run from the project root.")


def ledger_path():
    return os.path.join(repo_root(), LEDGER_REL)


def load():
    p = ledger_path()
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(data):
    p = ledger_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Ledger saved: {p}")


def head_commit():
    return sh(["git", "rev-parse", "HEAD"])


def changed_files_since(commit):
    try:
        out = sh(["git", "diff", "--name-only", f"{commit}..HEAD"])
    except RuntimeError:
        return None  # commit unknown (rebase/squash) -> treat as changed
    files = [l for l in out.splitlines() if l.strip()]
    # include uncommitted changes too (raw output: porcelain leading chars matter)
    r = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
    if r.returncode == 0:
        for l in r.stdout.splitlines():
            if len(l) > 3:
                pathpart = l[3:].split(" -> ")[-1].strip().strip('"')
                files.append(pathpart.rstrip("/"))
    return set(files)


def feature_changed(feature, changed):
    if changed is None:
        return True
    for pattern in feature.get("files", []):
        for f in changed:
            if fnmatch.fnmatch(f, pattern) or f == pattern or f.startswith(pattern.rstrip("/*") + "/"):
                return True
    return False


def cmd_init(args):
    if load() is not None and not args.force:
        sys.exit("Ledger already exists. Use --force to recreate.")
    data = {"created": datetime.now(timezone.utc).isoformat(), "features": {}}
    save(data)
    print("Empty ledger created. Add features with: ledger.py add --feature NAME --files glob1,glob2")


def cmd_add(args):
    data = load() or {"created": datetime.now(timezone.utc).isoformat(), "features": {}}
    data["features"][args.feature] = {
        "description": args.desc or "",
        "files": [s.strip() for s in args.files.split(",") if s.strip()],
        "last_tested_commit": None,
        "last_tested_at": None,
        "last_result": None,
        "open_bugs": 0,
        "history": [],
    }
    save(data)


def cmd_record(args):
    data = load()
    if data is None:
        sys.exit("No ledger. Run init first.")
    f = data["features"].get(args.feature)
    if f is None:
        sys.exit(f"Unknown feature '{args.feature}'. Add it first with `add`.")
    now = datetime.now(timezone.utc).isoformat()
    commit = head_commit()
    f["last_tested_commit"] = commit
    f["last_tested_at"] = now
    f["last_result"] = args.result
    f["open_bugs"] = args.bugs
    f["history"].append({"at": now, "commit": commit, "result": args.result,
                         "bugs": args.bugs, "notes": args.notes or ""})
    save(data)
    print(f"Recorded {args.feature}: {args.result} ({args.bugs} bugs) @ {commit[:8]}")


def buckets(data):
    new, changed_b, untested, failed, ok = [], [], [], [], []
    for name, f in data["features"].items():
        if f["last_tested_commit"] is None:
            untested.append(name)
            continue
        ch = changed_files_since(f["last_tested_commit"])
        if feature_changed(f, ch):
            changed_b.append(name)
        elif f["last_result"] == "fail" or f.get("open_bugs", 0) > 0:
            failed.append(name)
        else:
            ok.append(name)
    return new, changed_b, untested, failed, ok


def cmd_scope(_args):
    data = load()
    if data is None:
        print("NO LEDGER — first run. Discover the app's features (routes/pages/modals), "
              "then `init` and `add` them. Everything is in scope.")
        return
    _, changed_b, untested, failed, ok = buckets(data)
    print("=== QA SCOPE ===")
    print(f"CHANGED (retest required): {changed_b or '—'}")
    print(f"UNTESTED (never tested):   {untested or '—'}")
    print(f"FAILED/open bugs (verify): {failed or '—'}")
    print(f"Up to date (skip):         {len(ok)} feature(s)")
    total = changed_b + untested + failed
    print(f"\nIn scope: {len(total)} feature(s): {total or 'nothing — all green'}")


def cmd_status(_args):
    data = load()
    if data is None:
        sys.exit("No ledger. Run init first.")
    print(f"{'FEATURE':30} {'RESULT':8} {'BUGS':5} {'TESTED AT':26} COMMIT")
    for name, f in sorted(data["features"].items()):
        print(f"{name[:30]:30} {str(f['last_result']):8} {str(f.get('open_bugs', 0)):5} "
              f"{str(f['last_tested_at'])[:26]:26} {str(f['last_tested_commit'])[:8]}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("init"); sp.add_argument("--force", action="store_true"); sp.set_defaults(fn=cmd_init)
    sp = sub.add_parser("add")
    sp.add_argument("--feature", required=True); sp.add_argument("--files", required=True)
    sp.add_argument("--desc"); sp.set_defaults(fn=cmd_add)
    sp = sub.add_parser("record")
    sp.add_argument("--feature", required=True)
    sp.add_argument("--result", required=True, choices=["pass", "fail"])
    sp.add_argument("--bugs", type=int, default=0); sp.add_argument("--notes")
    sp.set_defaults(fn=cmd_record)
    sub.add_parser("scope").set_defaults(fn=cmd_scope)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
