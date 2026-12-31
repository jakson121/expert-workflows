"""Install or verify Expert Workflows for Codex without network access."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SKILLS = ("expert-acceptance", "universal-workflow", "multi-agent-brief")
INTERVIEW = "grilling"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(folder):
    """Only files inside this folder. Don't follow local customization links."""
    out = {}
    for path in folder.rglob("*"):
        require(not path.is_symlink() and path.resolve() == folder.resolve() / path.relative_to(folder),
                f"Review linked path manually: {path}")
        if path.is_file():
            out[path.relative_to(folder).as_posix()] = digest(path)
    return out


def bundle():
    expected = {}
    for row in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        value, name = row.split("  ", 1)
        require(name not in expected, f"Repeated manifest entry: {name}")
        expected[name] = value
    actual = {f"{area}/{k}": v for area in ("skills", "dependencies", "_workflow_yaml")
              for k, v in inventory(ROOT / area).items()}
    changed = sorted(k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k))
    require(not changed, f"Package mismatch. Download a fresh copy: {changed}")
    files = {n: ROOT / "skills" / n for n in SKILLS}
    files[INTERVIEW] = ROOT / "dependencies" / INTERVIEW
    versions = set()
    for name, folder in files.items():
        meta = (folder / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[1]
        require(f"name: {name}" in meta.splitlines(), f"Invalid skill: {name}")
        if name in SKILLS:
            match = re.search(r'^  version: "([\d.]+)"$', meta, re.M)
            require(match, f"Missing version: {name}")
            versions.add(match[1])
    require(len(versions) == 1, "The workflow versions do not match.")
    return versions.pop(), files


def check_interview(folder):
    """Catch missing metadata or instructions without pinning a user's local version."""
    source = folder / "SKILL.md"
    message = f"Check existing grilling: {source}. Expected a name, description and instructions."
    require(source.is_file(), message)
    parts = re.split(r"^---[ \t]*$", source.read_text(encoding="utf-8-sig"), maxsplit=2, flags=re.M)
    require(len(parts) == 3 and not parts[0].strip() and parts[2].strip(), message)
    # Load the bundled node reader only after bundle() has checked its files.
    from _workflow_yaml import skill_fields
    fields = skill_fields(parts[1])
    require(fields.get("name") == INTERVIEW and fields.get("description"), message)


def plan(home, roots, args, records, files):
    actions = []
    for name, source in files.items():
        found = [r / name for r in roots if os.path.lexists(r / name)]
        require(len(found) < 2, f"Duplicate {name}. Keep one copy: {found}")
        dest = found[0] if found else roots[0] / name
        if found and name == INTERVIEW:
            check_interview(dest)
            print(f"KEEP   {dest} (existing interview skill, structure checked, never overwritten)")
            continue
        incoming = inventory(source)
        if name == INTERVIEW:
            incoming["LICENSE"] = digest(ROOT / "dependencies/grilling-LICENSE.txt")
        if found:
            require(dest.is_dir() and (dest / "SKILL.md").is_file(), f"Name in use: {dest}")
            current = inventory(dest)
            if current == incoming:
                print(f"OK     {dest}")
                continue
            require(not args.check and args.update,
                    f"Different files at {dest}. Review, then use --update for a managed copy.")
            require(dest.resolve() == dest and records.get(name) == current,
                    f"Unmanaged or edited. Back up and merge manually: {dest}")
        else:
            require(not args.check, f"Missing {name}. Run install.py first.")
            current = None
        print(f"{'UPDATE' if found else 'ADD':6} {dest}")
        actions.append((name, source, dest, current, incoming))
    return actions


def apply(actions, state, records):
    if not actions:
        return
    state.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = state / "backups" / stamp
    lock = state / "install.lock"
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        with tempfile.TemporaryDirectory(dir=state) as temp:
            stage = Path(temp)
            for name, source, _, _, incoming in actions:
                shutil.copytree(source, stage / name)
                if name == INTERVIEW:
                    shutil.copyfile(ROOT / "dependencies/grilling-LICENSE.txt", stage / name / "LICENSE")
                require(inventory(stage / name) == incoming, f"Staging failed: {name}")
                records[name] = incoming
            receipt = stage / "managed.json"
            receipt.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
            undo = []
            try:
                for name, _, dest, current, incoming in actions:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    if current is not None:
                        require(inventory(dest) == current, f"Changed since preview: {dest}")
                        backup.mkdir(parents=True, exist_ok=True)
                        dest.rename(backup / name)
                        undo.append((backup / name, dest))
                    require(not os.path.lexists(dest), f"Destination now exists: {dest}")
                    (stage / name).rename(dest)
                    undo.append((dest, stage / name))
                    require(inventory(dest) == incoming, f"Verification failed: {dest}")
                receipt.replace(state / "managed.json")
            except BaseException:
                for source, destination in reversed(undo):
                    source.rename(destination)
                raise
    finally:
        lock.unlink()
    if backup.exists():
        print(f"Prior copies: {backup}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--home", type=Path, help="Use an isolated home directory, e.g. for tests")
    ap.add_argument("--dry-run", action="store_true", help="Show the plan without writing")
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="Verify package and installed files")
    modes.add_argument("--update", action="store_true", help="Upgrade unmodified managed workflows")
    args = ap.parse_args()
    home = (args.home or Path.home()).expanduser().resolve()
    roots = [home / ".agents/skills", home / ".codex/skills"]
    if not args.home and os.getenv("CODEX_HOME"):
        extra = Path(os.environ["CODEX_HOME"]).expanduser().resolve() / "skills"
        if extra not in roots:
            roots.append(extra)
    version, files = bundle()
    print("Expert Workflows", version)
    state = home / ".expert-workflows"
    record = state / "managed.json"
    records = json.loads(record.read_text(encoding="utf-8")) if record.is_file() else {}
    require(isinstance(records, dict), f"Invalid installation record: {record}")
    actions = plan(home, roots, args, records, files)
    if not (args.dry_run or args.check):
        apply(actions, state, records)
    print("Dry run complete." if args.dry_run else "Verification complete." if args.check
          else "Ready. Start a new Codex conversation and enter $universal-workflow.")


if __name__ == "__main__":
    # Keep the offline installer tree unchanged across ordinary installs and checks.
    sys.dont_write_bytecode = True
    try:
        main()
    except (OSError, ValueError, IndexError) as err:
        sys.exit(f"Stopped: {err}")
